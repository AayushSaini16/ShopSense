from sqlalchemy.orm import Session

from app.core.security import hash_password

from app.repositories.user_repository import (
    UserRepository,
)

from app.schemas.user import (
    UserRegister,
    UserResponse,
)


class EmailAlreadyRegisteredError(Exception):
    pass


class AuthService:

    def __init__(self, db: Session):

        self.db = db

        self.user_repository = UserRepository(db)


    def register(
        self,
        user_data: UserRegister,
    ) -> UserResponse:

        # Hash the supplied password

        password_hash = hash_password(
            user_data.password.get_secret_value()
        )

        try:

            # Insert customer

            user = self.user_repository.create(
                name=user_data.name,
                email=str(user_data.email),
                password_hash=password_hash,
            )

            # Handle duplicate email

            if user is None:

                raise EmailAlreadyRegisteredError()


            # Build safe response

            response = UserResponse.model_validate(
                user
            )


            # Persist registration

            self.db.commit()

            return response


        except Exception:

            self.db.rollback()

            raise