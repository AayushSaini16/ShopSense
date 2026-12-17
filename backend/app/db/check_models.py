from sqlalchemy.orm import configure_mappers

import app.models
from app.db.base import Base


def check_models() -> None:
    configure_mappers()

    print("\nRegistered database tables")
    print("-" * 50)

    for table in Base.metadata.sorted_tables:
        print(f"\nTable: {table.name}")

        for column in table.columns:
            print(
                f"  {column.name:<20} "
                f"{str(column.type):<25} "
                f"Nullable: {column.nullable}"
            )

        for foreign_key in table.foreign_keys:
            print(
                f"\n  Foreign Key: "
                f"{foreign_key.parent.name} -> "
                f"{foreign_key.target_fullname}"
            )

    assert "categories" in Base.metadata.tables
    assert "products" in Base.metadata.tables

    print("\nAll models registered successfully.")


if __name__ == "__main__":
    check_models()