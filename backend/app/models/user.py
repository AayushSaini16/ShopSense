from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    Index,
    String,
    Text,
    func,
    true,
)

from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class User(Base):

    __tablename__ = "users"

    __table_args__ = (

        CheckConstraint(
            "role IN ('customer', 'admin')",
            name="ck_users_valid_role",
        ),

        CheckConstraint(
            "length(trim(name)) >= 2",
            name="ck_users_name_length",
        ),

    )


    # Primary key

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )


    # User information

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )


    email: Mapped[str] = mapped_column(
        String(254),
        nullable=False,
    )


    # Authentication

    password_hash: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )


    # Authorization

    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="customer",
        server_default="customer",
    )


    # Account status

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=true(),
    )


    # Timestamps

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


# Case-insensitive unique email index

Index(
    "uq_users_email_lower",
    func.lower(User.email),
    unique=True,
)