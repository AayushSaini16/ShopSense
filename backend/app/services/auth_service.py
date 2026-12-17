from sqlalchemy.orm import Session

from app.core.config import get_settings

from app.core.security import (
    hash_password,
    verify_password,
    needs_rehash,
    password_hasher,
)

from app.core.jwt import create_access_token

from app.repositories.user_repository import (
    UserRepository,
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


# Dummy hash for unknown accounts

DUMMY_PASSWORD_HASH = password_hasher.hash(
    "ShopSense internal dummy verification value"
)


class EmailAlreadyRegisteredError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


class AuthService:

    def __init__(self, db: Session):

        self.db = db

        self.user_repository = UserRepository(db)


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
    ) -> TokenResponse:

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


        # Upgrade older password hashes

        if needs_rehash(user.password_hash):

            try:

                user.password_hash = password_hasher.hash(
                    password
                )

                self.db.commit()

            except Exception:

                self.db.rollback()

                raise


        # Generate JWT

        access_token = create_access_token(
            user.id
        )

        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=(
                settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES
                * 60
            ),
        )