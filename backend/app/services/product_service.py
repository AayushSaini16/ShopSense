from app.repositories.postgres_product_repository import (
    PostgresProductRepository,
)

from app.schemas.product import (
    ProductCreate,
    ProductResponse,
    ProductReplace,
    ProductUpdate,
    PaginatedProductResponse,
)


class ProductService:

    def __init__(
        self,
        repository: PostgresProductRepository,
    ):
        self.repository = repository

    # Retrieve products

    def get_products(
        self,
        search: str | None = None,
        category: str | None = None,
        min_price: int | None = None,
        max_price: int | None = None,
        min_rating: float | None = None,
        min_discount: int | None = None,
        sort_by: str = "default",
        limit: int = 12,
        offset: int = 0,
    ) -> PaginatedProductResponse:

        # Validate price range

        if (
            min_price is not None
            and max_price is not None
            and min_price > max_price
        ):
            raise ValueError(
                "Minimum price cannot exceed maximum price"
            )

        # Retrieve filtered products

        return self.repository.get_products(
            search=search,
            category=category,
            min_price=min_price,
            max_price=max_price,
            min_rating=min_rating,
            min_discount=min_discount,
            sort_by=sort_by,
            limit=limit,
            offset=offset,
        )
    # Retrieve a single product

    def get_product_by_id(
        self,
        product_id: int,
    ) -> ProductResponse | None:

        return self.repository.get_by_id(
            product_id
        )

        # Retrieve multiple products by IDs

    def get_products_by_ids(
        self,
        product_ids: list[int],
    ) -> list[ProductResponse]:

        return self.repository.get_by_ids(
            product_ids
        )

    # Create a product

    def create_product(
        self,
        product: ProductCreate,
    ) -> ProductResponse:

        return self.repository.create(
            product
        )

    # Replace a product

    def replace_product(
        self,
        product_id: int,
        product: ProductReplace,
    ) -> ProductResponse | None:

        return self.repository.replace(
            product_id,
            product,
        )

    # Partially update a product

    def update_product(
        self,
        product_id: int,
        product: ProductUpdate,
    ) -> ProductResponse | None:

        return self.repository.update(
            product_id,
            product,
        )

    # Delete a product

    def delete_product(
        self,
        product_id: int,
    ) -> bool:

        return self.repository.delete(
            product_id
        )