from app.repositories.product_repository import (
    ProductRepository,
)

from app.schemas.product import (
    ProductCreate,
    ProductResponse,
)


class ProductService:

    def __init__(
        self,
        repository: ProductRepository,
    ):

        self.repository = repository


    def get_products(
        self,
        search: str | None = None,
        category: str | None = None,
        min_price: int | None = None,
        max_price: int | None = None,
    ) -> list[ProductResponse]:

        if (
            min_price is not None
            and max_price is not None
            and min_price > max_price
        ):

            raise ValueError(
                "Minimum price cannot exceed maximum price"
            )

        products = self.repository.get_all()

        # Search filtering

        if search:

            search_terms = search.lower().split()

            products = [

                product

                for product in products

                if all(

                    term in (
                        f"{product.name} "
                        f"{product.brand} "
                        f"{product.category}"
                    ).lower()

                    for term in search_terms

                )

            ]

        # Category filtering

        if category:

            products = [

                product

                for product in products

                if product.category.lower()
                == category.strip().lower()

            ]

        # Minimum price filtering

        if min_price is not None:

            products = [

                product

                for product in products

                if product.price >= min_price

            ]

        # Maximum price filtering

        if max_price is not None:

            products = [

                product

                for product in products

                if product.price <= max_price

            ]

        return products


    def get_product_by_id(
        self,
        product_id: int,
    ) -> ProductResponse | None:

        return self.repository.get_by_id(
            product_id
        )


    def create_product(
        self,
        product: ProductCreate,
    ) -> ProductResponse:

        return self.repository.create(product)