from datetime import datetime

from uuid import UUID, uuid4

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    func,
)

from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
)

from app.db.base import Base


class RefreshToken(Base):

    __tablename__ = "refresh_tokens"

    __table_args__ = (

        CheckConstraint(
            "expires_at > created_at",
            name="ck_refresh_tokens_valid_expiration",
        ),

        CheckConstraint(
            "replaced_by_id IS NULL OR replaced_by_id <> id",
            name="ck_refresh_tokens_no_self_replacement",
        ),

        CheckConstraint(
            "replaced_by_id IS NULL OR revoked_at IS NOT NULL",
            name="ck_refresh_tokens_replacement_revoked",
        ),

        Index(
            "ix_refresh_tokens_user_family",
            "user_id",
            "family_id",
        ),

    )


    # Primary key

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )


    # Customer reference

    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "users.id",
            ondelete="CASCADE",
        ),
        nullable=False,
    )


    # SHA-256 hash of the token

    token_hash: Mapped[str] = mapped_column(
        String(64),
        unique=True,
        nullable=False,
    )


    # Login session identifier

    family_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        default=uuid4,
        nullable=False,
        index=True,
    )


    # Token creation time

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


    # Token expiration time

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True,
    )


    # Token revocation time

    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )


    # Replacement token reference

    replaced_by_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "refresh_tokens.id",
            ondelete="SET NULL",
        ),
        nullable=True,
        unique=True,
    )