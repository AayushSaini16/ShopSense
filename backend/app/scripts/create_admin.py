from getpass import getpass

from pydantic import ValidationError

from sqlalchemy.exc import IntegrityError

from app.db.database import SessionLocal

from app.models import User

from app.schemas.user import UserRegister

from app.core.security import hash_password

from app.repositories.user_repository import (
    UserRepository,
)


def create_admin() -> None:

    print("\nShopSense Administrator Setup")

    print("-" * 40)


    name = input("Enter administrator name: ")

    email = input("Enter administrator email: ")

    password = getpass(
        "Enter administrator password: "
    )

    confirm_password = getpass(
        "Confirm administrator password: "
    )


    if password != confirm_password:

        print("Passwords do not match.")

        return


    try:

        admin_data = UserRegister(
            name=name,
            email=email,
            password=password,
        )

    except ValidationError as error:

        print("\nInvalid administrator details.")

        for item in error.errors():

            print(
                f"{item['loc']}: {item['msg']}"
            )

        return


    with SessionLocal() as db:

        repository = UserRepository(db)

        existing_user = repository.get_by_email(
            str(admin_data.email)
        )

        if existing_user is not None:

            print(
                "An account already exists with this email."
            )

            return


        admin = User(
            name=admin_data.name,
            email=str(admin_data.email),
            password_hash=hash_password(
                admin_data.password.get_secret_value()
            ),
            role="admin",
            is_active=True,
        )


        try:

            db.add(admin)

            db.commit()

        except IntegrityError:

            db.rollback()

            print(
                "Could not create administrator account."
            )

            return


        print("\nAdministrator created successfully.")

        print(f"ID: {admin.id}")

        print(f"Name: {admin.name}")

        print(f"Email: {admin.email}")

        print(f"Role: {admin.role}")


if __name__ == "__main__":

    create_admin()