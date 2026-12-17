from datetime import datetime

from uuid import UUID, uuid4

from sqlalchemy import select, update

from sqlalchemy.orm import Session

from app.models import RefreshToken, User


class RefreshTokenRepository:

    def __init__(self, db: Session):

        self.db = db


    # Create refresh token record

    def create(
        self,
        user_id: int,
        token_hash: str,
        expires_at: datetime,
        family_id: UUID | None = None,
    ) -> RefreshToken:

        refresh_token = RefreshToken(
            user_id=user_id,
            token_hash=token_hash,
            family_id=family_id or uuid4(),
            expires_at=expires_at,
        )

        self.db.add(refresh_token)

        self.db.flush()

        return refresh_token


    # Retrieve refresh token

    def get_by_hash(
        self,
        token_hash: str,
    ) -> RefreshToken | None:

        statement = (
            select(RefreshToken)
            .where(
                RefreshToken.token_hash == token_hash
            )
        )

        return self.db.scalar(statement)


    # Lock the customer during session operations

    def lock_token_owner(
        self,
        token_hash: str,
    ) -> User | None:

        statement = (
            select(User)
            .join(
                RefreshToken,
                RefreshToken.user_id == User.id,
            )
            .where(
                RefreshToken.token_hash == token_hash
            )
            .with_for_update(of=User)
            .execution_options(
                populate_existing=True
            )
        )

        return self.db.scalar(statement)


    # Retrieve and lock token record

    def get_for_update(
        self,
        token_hash: str,
    ) -> RefreshToken | None:

        statement = (
            select(RefreshToken)
            .where(
                RefreshToken.token_hash == token_hash
            )
            .with_for_update()
            .execution_options(
                populate_existing=True
            )
        )

        return self.db.scalar(statement)


    # Revoke an individual refresh token

    def revoke(
        self,
        token: RefreshToken,
        revoked_at: datetime,
        replaced_by_id: int | None = None,
    ) -> None:

        token.revoked_at = revoked_at

        token.replaced_by_id = replaced_by_id

        self.db.flush()


    # Revoke all active tokens in a session family

    def revoke_family(
        self,
        family_id: UUID,
        revoked_at: datetime,
    ) -> None:

        statement = (
            update(RefreshToken)
            .where(
                RefreshToken.family_id == family_id,
                RefreshToken.revoked_at.is_(None),
            )
            .values(
                revoked_at=revoked_at
            )
        )

        self.db.execute(statement)

        # Revoke all refresh tokens belonging to a customer

    def revoke_all_for_user(
        self,
        user_id: int,
        revoked_at: datetime,
    ) -> None:

        statement = (
            update(RefreshToken)
            .where(
                RefreshToken.user_id == user_id,
                RefreshToken.revoked_at.is_(None),
            )
            .values(
                revoked_at=revoked_at
            )
        )

        self.db.execute(statement)


    # Retrieve active refresh sessions

    def get_active_sessions(
        self,
        user_id: int,
        current_time: datetime,
    ) -> list[RefreshToken]:

        statement = (
            select(RefreshToken)
            .where(
                RefreshToken.user_id == user_id,
                RefreshToken.revoked_at.is_(None),
                RefreshToken.expires_at > current_time,
            )
            .order_by(
                RefreshToken.created_at.desc()
            )
        )

        return list(
            self.db.scalars(statement).all()
        )