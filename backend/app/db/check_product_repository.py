from app.db.database import SessionLocal

from app.repositories.postgres_product_repository import (
    PostgresProductRepository,
)


def check_repository():

    with SessionLocal() as db:

        repository = PostgresProductRepository(db)

        print("\n1. FETCH ALL PRODUCTS")

        result = repository.get_products()

        print("Total products:", result.total)

        for product in result.items:

            print(
                product.id,
                product.name,
                product.price,
                product.category,
            )

        print("\n2. FETCH PRODUCT BY ID")

        product = repository.get_by_id(1)

        if product is not None:

            print(
                product.model_dump_json(
                    indent=2
                )
            )

        print("\n3. SEARCH PRODUCTS")

        result = repository.get_products(
            search="Nike"
        )

        for product in result.items:
            print(product.name)

        print("\n4. PRICE FILTER")

        result = repository.get_products(
            max_price=5000
        )

        for product in result.items:

            print(
                product.name,
                product.price,
            )

            assert product.price <= 5000

        print("\n5. SORT BY PRICE")

        result = repository.get_products(
            sort_by="price-asc"
        )

        prices = [
            product.price
            for product in result.items
        ]

        print(prices)

        assert prices == sorted(prices)

        print("\n6. PAGINATION")

        result = repository.get_products(
            limit=3,
            offset=0,
        )

        print("Total:", result.total)
        print("Returned:", len(result.items))
        print("Has more:", result.has_more)

        assert result.total > 0

        assert len(result.items) == min(
            3,
            result.total,
        )

        assert result.has_more == (
            result.total > 3
        )

        print("\nRepository checks passed.")


if __name__ == "__main__":
    check_repository()