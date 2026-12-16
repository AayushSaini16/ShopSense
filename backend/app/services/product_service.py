from app.repositories.product_repository import (
    ProductRepository,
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
        repository: ProductRepository,
    ):

        self.repository = repository


    def get_products(
        self,
        search: str | None = None,
        category: str | None = None,
        min_price: int | None = None,
        max_price: int | None = None,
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

        # Minimum price

        if min_price is not None:

            products = [

                product

                for product in products

                if product.price >= min_price

            ]

        # Maximum price

        if max_price is not None:

            products = [

                product

                for product in products

                if product.price <= max_price

            ]

        # Sorting

        if sort_by == "price-asc":

            products.sort(
                key=lambda product: (
                    product.price,
                    product.id,
                )
            )

        elif sort_by == "price-desc":

            products.sort(
                key=lambda product: (
                    -product.price,
                    product.id,
                )
            )

        elif sort_by == "rating-desc":

            products.sort(
                key=lambda product: (
                    -product.rating,
                    product.id,
                )
            )

        elif sort_by == "popular":

            products.sort(
                key=lambda product: (
                    -product.reviews,
                    product.id,
                )
            )

        else:

            products.sort(
                key=lambda product: product.id
            )

        # Pagination

        total = len(products)

        paginated_products = products[
            offset:offset + limit
        ]

        has_more = offset + limit < total

        return PaginatedProductResponse(
            total=total,
            limit=limit,
            offset=offset,
            has_more=has_more,
            items=paginated_products,
        )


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


    def replace_product(
        self,
        product_id: int,
        product: ProductReplace,
    ) -> ProductResponse | None:

        return self.repository.replace(
            product_id,
            product,
        )


    def update_product(
        self,
        product_id: int,
        product: ProductUpdate,
    ) -> ProductResponse | None:

        return self.repository.update(
            product_id,
            product,
        )


    def delete_product(
        self,
        product_id: int,
    ) -> bool:

        return self.repository.delete(
            product_id
        )