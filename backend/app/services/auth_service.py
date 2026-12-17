from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.config import get_settings

from app.core.security import (
    hash_password,
    verify_password,
    needs_rehash,
    password_hasher,
)

from app.core.jwt import create_access_token

from app.core.refresh import (
    generate_refresh_token,
    hash_refresh_token,
    get_refresh_expiration,
)

from app.repositories.user_repository import (
    UserRepository,
)

from app.repositories.refresh_token_repository import (
    RefreshTokenRepository,
)

from app.schemas.user import (
    UserRegister,
    UserResponse,
)

from app.schemas.auth import (
    UserLogin,
    TokenResponse,
)


settings = get_settings()


DUMMY_PASSWORD_HASH = password_hasher.hash(
    "ShopSense internal dummy verification value"
)


class EmailAlreadyRegisteredError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


class InvalidRefreshTokenError(Exception):
    pass


class AuthService:

    def __init__(self, db: Session):

        self.db = db

        self.user_repository = UserRepository(db)

        self.refresh_token_repository = (
            RefreshTokenRepository(db)
        )

    # Customer registration

    def register(
        self,
        user_data: UserRegister,
    ) -> UserResponse:

        password_hash = hash_password(
            user_data.password.get_secret_value()
        )

        try:

            user = self.user_repository.create(
                name=user_data.name,
                email=str(user_data.email),
                password_hash=password_hash,
            )

            if user is None:

                raise EmailAlreadyRegisteredError()

            response = UserResponse.model_validate(
                user
            )

            self.db.commit()

            return response

        except Exception:

            self.db.rollback()

            raise

    # Customer login

    def login(
        self,
        credentials: UserLogin,
    ) -> tuple[TokenResponse, str]:

        user = self.user_repository.get_by_email(
            str(credentials.email)
        )

        password = credentials.password.get_secret_value()

        stored_hash = (
            user.password_hash
            if user is not None
            else DUMMY_PASSWORD_HASH
        )

        password_valid = verify_password(
            password,
            stored_hash,
        )

        if (
            user is None
            or not password_valid
            or not user.is_active
        ):

            raise InvalidCredentialsError()

        try:

            # Upgrade outdated password hashes

            if needs_rehash(user.password_hash):

                user.password_hash = (
                    password_hasher.hash(password)
                )

            # Generate access token

            access_token = create_access_token(
                user.id
            )

            # Generate refresh token

            refresh_token = generate_refresh_token()

            # Hash refresh token

            token_hash = hash_refresh_token(
                refresh_token
            )

            # Calculate session expiration

            expires_at = get_refresh_expiration()

            # Store refresh token hash

            self.refresh_token_repository.create(
                user_id=user.id,
                token_hash=token_hash,
                expires_at=expires_at,
            )

            # Prepare access token response

            token_response = TokenResponse(
                access_token=access_token,
                token_type="bearer",
                expires_in=(
                    settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES
                    * 60
                ),
            )

            # Commit the complete transaction

            self.db.commit()

            return token_response, refresh_token

        except Exception:

            self.db.rollback()

            raise

    # Rotate refresh token and renew access token

    def refresh(
        self,
        raw_token: str,
    ) -> tuple[TokenResponse, str, int]:

        if not raw_token or len(raw_token) > 256:

            raise InvalidRefreshTokenError()

        token_hash = hash_refresh_token(
            raw_token
        )

        repository = self.refresh_token_repository

        try:

            # Lock customer before inspecting token

            user = repository.lock_token_owner(
                token_hash
            )

            if user is None:

                raise InvalidRefreshTokenError()

            # Retrieve token using row-level locking

            existing_token = repository.get_for_update(
                token_hash
            )

            if existing_token is None:

                raise InvalidRefreshTokenError()

            now = datetime.now(timezone.utc)

            # Detect reuse of a rotated token

            if existing_token.revoked_at is not None:

                if existing_token.replaced_by_id is not None:

                    repository.revoke_family(
                        family_id=existing_token.family_id,
                        revoked_at=now,
                    )

                    # Persist family revocation

                    self.db.commit()

                raise InvalidRefreshTokenError()

            # Reject expired tokens

            if existing_token.expires_at <= now:

                raise InvalidRefreshTokenError()

            # Reject inactive users

            if not user.is_active:

                repository.revoke_family(
                    family_id=existing_token.family_id,
                    revoked_at=now,
                )

                self.db.commit()

                raise InvalidRefreshTokenError()

            # Preserve original session expiration

            expires_at = existing_token.expires_at

            remaining_seconds = int(
                (expires_at - now).total_seconds()
            )

            if remaining_seconds <= 0:

                raise InvalidRefreshTokenError()

            # Generate replacement refresh token

            new_refresh_token = generate_refresh_token()

            new_token_hash = hash_refresh_token(
                new_refresh_token
            )

            # Insert replacement token

            replacement = repository.create(
                user_id=user.id,
                token_hash=new_token_hash,
                expires_at=expires_at,
                family_id=existing_token.family_id,
            )

            # Revoke old token

            repository.revoke(
                token=existing_token,
                revoked_at=now,
                replaced_by_id=replacement.id,
            )

            # Generate new access token

            access_token = create_access_token(
                user.id
            )

            # Prepare access token response

            token_response = TokenResponse(
                access_token=access_token,
                token_type="bearer",
                expires_in=(
                    settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES
                    * 60
                ),
            )

            # Commit rotation atomically

            self.db.commit()

            return (
                token_response,
                new_refresh_token,
                remaining_seconds,
            )

        except Exception:

            self.db.rollback()

            raise