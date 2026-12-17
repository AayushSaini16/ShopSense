from sqlalchemy import text

from sqlalchemy.exc import SQLAlchemyError

from app.db.database import engine


def check_connection() -> None:

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text(
                    """
                    SELECT
                        current_database() AS database_name,
                        current_user AS database_user,
                        current_timestamp AS server_time
                    """
                )
            )

            row = result.mappings().one()

            print("Database connection successful!")

            print(
                "Database:",
                row["database_name"]
            )

            print(
                "User:",
                row["database_user"]
            )

            print(
                "Server time:",
                row["server_time"]
            )

    except SQLAlchemyError as error:

        print("Database connection failed.")

        print("Error:", error)

        raise SystemExit(1) from error


if __name__ == "__main__":

    check_connection()