import json
from pathlib import Path

from pydantic import TypeAdapter
from sqlalchemy import select, text

from app.db.database import SessionLocal
from app.models import Category, Product
from app.schemas.product import ProductResponse


SEED_FILE = Path(__file__).resolve().parent / "products.json"

DEFAULT_STOCK = 50


def load_seed_products() -> list[ProductResponse]:
    """
    Load and validate products from the seed JSON file.
    """

    if not SEED_FILE.exists():
        raise FileNotFoundError(
            f"Seed file not found: {SEED_FILE}"
        )

    with SEED_FILE.open(
        "r",
        encoding="utf-8-sig",
    ) as file:
        raw_products = json.load(file)

    if not isinstance(raw_products, list):
        raise ValueError(
            "Expected a JSON array of products."
        )

    if not raw_products:
        raise ValueError(
            "The seed file contains no products."
        )

    adapter = TypeAdapter(list[ProductResponse])

    products = adapter.validate_python(raw_products)

    product_ids = [product.id for product in products]

    if len(product_ids) != len(set(product_ids)):
        raise ValueError(
            "Duplicate product IDs found in seed data."
        )

    return products


def seed_products() -> None:
    """
    Populate categories and products in PostgreSQL.
    """

    products = load_seed_products()

    print(f"Loaded {len(products)} products.")

    with SessionLocal.begin() as db:

        # Extract unique category names

        category_names = sorted({
            product.category.strip()
            for product in products
        })

        if any(not name for name in category_names):
            raise ValueError(
                "Category names cannot be empty."
            )

        # Fetch existing categories

        existing_categories = db.scalars(
            select(Category)
        ).all()

        category_map = {
            category.name: category
            for category in existing_categories
        }

        categories_added = 0

        # Insert missing categories

        for name in category_names:

            if name not in category_map:

                category = Category(name=name)

                db.add(category)

                category_map[name] = category

                categories_added += 1

        # Obtain generated category IDs

        db.flush()

        # Fetch existing products

        existing_products = {
            product.id: product
            for product in db.scalars(
                select(Product)
            ).all()
        }

        new_products = []

        skipped_products = 0

        for item in products:

            existing = existing_products.get(item.id)

            if existing is not None:

                if existing.name != item.name:
                    raise ValueError(
                        f"Product ID {item.id} already belongs "
                        f"to a different product."
                    )

                skipped_products += 1
                continue

            category = category_map[
                item.category.strip()
            ]

            product = Product(
                id=item.id,
                name=item.name,
                brand=item.brand,
                category_id=category.id,
                price=item.price,
                original_price=item.originalPrice,
                description=item.description,
                image=str(item.image),
                initial_rating=item.rating,
                initial_review_count=item.reviews,
                stock=DEFAULT_STOCK,
                is_active=True,
            )

            new_products.append(product)

        # Add products to the session

        db.add_all(new_products)

        db.flush()

        # Synchronize the PostgreSQL ID sequence

        if new_products:
            db.execute(
                text("""
                    SELECT setval(
                        pg_get_serial_sequence(
                            'products',
                            'id'
                        ),
                        GREATEST(
                            (SELECT MAX(id) FROM products),
                            COALESCE(
                                pg_sequence_last_value(
                                    pg_get_serial_sequence(
                                        'products', 'id'
                                    )::regclass
                                ),
                                1
                            )
                        ),
                        true
                    )
                """)
            )

    print("\nDatabase seeding completed successfully.")

    print(f"Categories added: {categories_added}")

    print(f"Products added: {len(new_products)}")

    print(f"Products skipped: {skipped_products}")


if __name__ == "__main__":
    seed_products()