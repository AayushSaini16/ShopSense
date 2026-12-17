from datetime import datetime

from uuid import UUID, uuid4

from sqlalchemy import select

from sqlalchemy.orm import Session

from app.models import RefreshToken


class RefreshTokenRepository:

    def __init__(self, db: Session):

        self.db = db


    # Create a refresh token record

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


    # Retrieve token using its hash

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