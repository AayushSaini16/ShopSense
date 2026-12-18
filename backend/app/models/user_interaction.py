from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    func,
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
)

from app.db.base import Base


class UserInteraction(Base):

    __tablename__ = "user_interactions"

    __table_args__ = (

        CheckConstraint(
            "interaction_type IN "
            "('view', 'wishlist', 'cart')",
            name="ck_interaction_type",
        ),

        UniqueConstraint(
            "user_id",
            "product_id",
            "interaction_type",
            name="uq_user_product_interaction",
        ),

        Index(
            "ix_interactions_user_created",
            "user_id",
            "created_at",
        ),

        Index(
            "ix_interactions_product_id",
            "product_id",
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "users.id",
            ondelete="CASCADE",
        ),
        nullable=False,
    )

    product_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "products.id",
            ondelete="CASCADE",
        ),
        nullable=False,
    )

    interaction_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )