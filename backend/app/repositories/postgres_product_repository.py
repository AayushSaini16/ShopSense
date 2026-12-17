from sqlalchemy import Numeric, cast, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session, contains_eager

from app.models import Category, Product

from app.schemas.product import (
    ProductCreate,
    ProductReplace,
    ProductResponse,
    ProductUpdate,
    PaginatedProductResponse,
)


class PostgresProductRepository:

    def __init__(self, db: Session):
        self.db = db

    # -----------------------------------------
    # Convert database model to API response
    # -----------------------------------------

    @staticmethod
    def _to_response(product: Product) -> ProductResponse:

        return ProductResponse(
            id=product.id,
            name=product.name,
            brand=product.brand,
            category=product.category.name,
            price=product.price,
            originalPrice=product.original_price,
            description=product.description,
            image=product.image,
            rating=product.initial_rating,
            reviews=product.initial_review_count,
        )

    # -----------------------------------------
    # Get existing category or create a new one
    # -----------------------------------------

    def _get_or_create_category(
        self,
        category_name: str,
    ) -> Category:

        category_name = category_name.strip()

        statement = select(Category).where(
            Category.name == category_name
        )

        category = self.db.scalar(statement)

        if category is not None:
            return category

        insert_statement = (
            insert(Category)
            .values(name=category_name)
            .on_conflict_do_nothing(
                index_elements=[Category.name]
            )
        )

        self.db.execute(insert_statement)

        category = self.db.scalars(statement).one()

        return category

    # -----------------------------------------
    # Retrieve products with filters
    # -----------------------------------------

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

        statement = (
            select(Product)
            .join(Product.category)
            .where(Product.is_active.is_(True))
        )

        # Search products

        if search:

            search_terms = search.lower().split()

            searchable_text = func.concat_ws(
                " ",
                Product.name,
                Product.brand,
                Category.name,
            )

            for term in search_terms:

                statement = statement.where(
                    searchable_text.icontains(
                        term,
                        autoescape=True,
                    )
                )

        # Filter by category

        if category:

            statement = statement.where(
                func.lower(Category.name)
                == category.strip().lower()
            )

        # Minimum price

        if min_price is not None:

            statement = statement.where(
                Product.price >= min_price
            )

        # Maximum price

        if max_price is not None:

            statement = statement.where(
                Product.price <= max_price
            )

            # Minimum customer rating

        if min_rating is not None:

            statement = statement.where(
                Product.initial_rating >= min_rating
            )


        # Minimum discount percentage

        if min_discount is not None:

            discount_percentage = func.round(
                (
                    cast(
                        Product.original_price - Product.price,
                        Numeric,
                    )
                    * 100
                )
                / Product.original_price
            )

            statement = statement.where(
                discount_percentage >= min_discount
            )

        # Count matching products before pagination

        count_statement = (
            select(func.count())
            .select_from(statement.subquery())
        )

        total = self.db.scalar(count_statement) or 0

        # Sorting

        sort_options = {

            "price-asc": (
                Product.price.asc(),
                Product.id.asc(),
            ),

            "price-desc": (
                Product.price.desc(),
                Product.id.asc(),
            ),

            "rating-desc": (
                Product.initial_rating.desc(),
                Product.id.asc(),
            ),

            "popular": (
                Product.initial_review_count.desc(),
                Product.id.asc(),
            ),

            "default": (
                Product.id.asc(),
            ),
        }

        ordering = sort_options.get(
            sort_by,
            sort_options["default"],
        )

        statement = statement.order_by(*ordering)

        # Pagination and category loading

        statement = (
            statement
            .options(contains_eager(Product.category))
            .limit(limit)
            .offset(offset)
        )

        products = self.db.scalars(statement).all()

        return PaginatedProductResponse(
            total=total,
            limit=limit,
            offset=offset,
            has_more=offset + limit < total,
            items=[
                self._to_response(product)
                for product in products
            ],
        )

    # -----------------------------------------
    # Retrieve one product
    # -----------------------------------------

    def _get_active_product(
        self,
        product_id: int,
        *,
        for_update: bool = False,
    ) -> Product | None:

        statement = (
            select(Product)
            .join(Product.category)
            .options(contains_eager(Product.category))
            .where(
                Product.id == product_id,
                Product.is_active.is_(True),
            )
        )

        if for_update:
            statement = statement.with_for_update(
                of=Product
            )

        return self.db.scalar(statement)

    def get_by_id(
        self,
        product_id: int,
    ) -> ProductResponse | None:

        product = self._get_active_product(product_id)

        if product is None:
            return None

        return self._to_response(product)

        # Retrieve multiple products using IDs

    def get_by_ids(
        self,
        product_ids: list[int],
    ) -> list[ProductResponse]:

        if not product_ids:
            return []

        # Remove duplicates while preserving order

        unique_ids = list(
            dict.fromkeys(product_ids)
        )

        # Retrieve active products

        statement = (
            select(Product)
            .join(Product.category)
            .options(
                contains_eager(Product.category)
            )
            .where(
                Product.id.in_(unique_ids),
                Product.is_active.is_(True),
            )
        )

        products = self.db.scalars(
            statement
        ).all()

        # Create an ID-to-product mapping

        product_map = {
            product.id: self._to_response(product)
            for product in products
        }

        # Restore the original browsing order

        return [
            product_map[product_id]
            for product_id in unique_ids
            if product_id in product_map
        ]

    # -----------------------------------------
    # Create product
    # -----------------------------------------

    def create(
        self,
        product: ProductCreate,
    ) -> ProductResponse:

        category = self._get_or_create_category(
            product.category
        )

        new_product = Product(
            name=product.name,
            brand=product.brand,
            category=category,
            price=product.price,
            original_price=product.originalPrice,
            description=product.description,
            image=product.image,
            initial_rating=0.0,
            initial_review_count=0,
            stock=0,
            is_active=True,
        )

        self.db.add(new_product)

        self.db.flush()

        response = self._to_response(new_product)

        self.db.commit()

        return response

    # -----------------------------------------
    # Apply editable product fields
    # -----------------------------------------

    def _apply_product_data(
        self,
        existing: Product,
        product: ProductReplace,
    ) -> None:

        category = self._get_or_create_category(
            product.category
        )

        existing.name = product.name
        existing.brand = product.brand
        existing.category = category
        existing.price = product.price
        existing.original_price = product.originalPrice
        existing.description = product.description
        existing.image = product.image

    # -----------------------------------------
    # Replace product - PUT
    # -----------------------------------------

    def replace(
        self,
        product_id: int,
        product: ProductReplace,
    ) -> ProductResponse | None:

        existing = self._get_active_product(
            product_id,
            for_update=True,
        )

        if existing is None:
            return None

        self._apply_product_data(
            existing,
            product,
        )

        self.db.flush()

        response = self._to_response(existing)

        self.db.commit()

        return response

    # -----------------------------------------
    # Partial update - PATCH
    # -----------------------------------------

    def update(
        self,
        product_id: int,
        product: ProductUpdate,
    ) -> ProductResponse | None:

        existing = self._get_active_product(
            product_id,
            for_update=True,
        )

        if existing is None:
            return None

        existing_data = self._to_response(
            existing
        ).model_dump(
            exclude={"id", "rating", "reviews"}
        )

        update_data = product.model_dump(
            exclude_unset=True
        )

        merged_data = {
            **existing_data,
            **update_data,
        }

        validated_product = ProductReplace.model_validate(
            merged_data
        )

        self._apply_product_data(
            existing,
            validated_product,
        )

        self.db.flush()

        response = self._to_response(existing)

        self.db.commit()

        return response

    # -----------------------------------------
    # Soft delete product
    # -----------------------------------------

    def delete(
        self,
        product_id: int,
    ) -> bool:

        existing = self._get_active_product(
            product_id,
            for_update=True,
        )

        if existing is None:
            return False

        existing.is_active = False

        self.db.commit()

        return True