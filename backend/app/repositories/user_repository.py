from sqlalchemy import func, select

from sqlalchemy.dialects.postgresql import insert

from sqlalchemy.orm import Session

from app.models import User


class UserRepository:

    def __init__(self, db: Session):

        self.db = db


    # Retrieve user by email

    def get_by_email(
        self,
        email: str,
    ) -> User | None:

        statement = (
            select(User)
            .where(
                func.lower(User.email)
                == email.strip().lower()
            )
        )

        return self.db.scalar(statement)


    # Retrieve user by ID

    def get_by_id(
        self,
        user_id: int,
    ) -> User | None:

        return self.db.get(
            User,
            user_id,
        )


    # Create a new customer

    def create(
        self,
        name: str,
        email: str,
        password_hash: str,
    ) -> User | None:

        statement = (
            insert(User)
            .values(
                name=name,
                email=email.lower(),
                password_hash=password_hash,
                role="customer",
                is_active=True,
            )
            .on_conflict_do_nothing(
                index_elements=[
                    func.lower(User.email)
                ]
            )
            .returning(User)
        )

        user = self.db.scalars(
            statement
        ).one_or_none()

        return user