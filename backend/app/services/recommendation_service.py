import re

from functools import lru_cache

import numpy as np

from sklearn.feature_extraction.text import (
    TfidfVectorizer,
)

from sklearn.metrics.pairwise import (
    cosine_similarity,
)

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Product, Category

from app.repositories.postgres_product_repository import (
    PostgresProductRepository,
)

from app.schemas.recommendation import (
    SimilarProductsResponse,
)


# Cache the most recent catalogue representation

@lru_cache(maxsize=1)
def build_tfidf_matrix(
    descriptions: tuple[str, ...],
):

    vectorizer = TfidfVectorizer(
    lowercase=True,
    stop_words="english",
    ngram_range=(1, 2),
    sublinear_tf=True,
    norm="l2",
    dtype=np.float32,
)

    return vectorizer.fit_transform(
        descriptions
    )


class RecommendationService:

    def __init__(self, db: Session):

        self.db = db

        self.repository = (
            PostgresProductRepository(db)
        )

    def get_catalogue(self):

        statement = (
            select(
                Product.id,
                Product.name,
                Product.brand,
                Category.name.label("category"),
                Product.description,
            )
            .join(Product.category)
            .where(
                Product.is_active.is_(True)
            )
            .order_by(Product.id)
        )

        return self.db.execute(
            statement
        ).all()

    @staticmethod
    def create_product_text(product) -> str:

        # Give additional importance to
        # product name and category

        text = " ".join([
            product.name,
            product.name,
            product.brand,
            product.category,
            product.category,
            product.description,
        ])

        return text.lower().strip()

    def get_similar_products(
        self,
        product_id: int,
        limit: int = 4,
    ) -> SimilarProductsResponse | None:

        catalogue = self.get_catalogue()

        # Create product ID to row mapping

        product_to_index = {
            product.id: index
            for index, product in enumerate(
                catalogue
            )
        }

        # Product does not exist or is inactive

        if product_id not in product_to_index:

            return None

        # No other products are available

        if len(catalogue) <= 1:

            return SimilarProductsResponse(
                product_id=product_id,
                count=0,
                items=[],
            )

        # Prepare product text features

        descriptions = tuple(
            self.create_product_text(product)
            for product in catalogue
        )

        # Avoid an empty TF-IDF vocabulary

        if not any(
            re.search(r"\w", text)
            for text in descriptions
        ):

            return SimilarProductsResponse(
                product_id=product_id,
                count=0,
                items=[],
            )

        # Build or reuse the cached matrix

        try:

            tfidf_matrix = build_tfidf_matrix(
            descriptions
        )

        except ValueError as exc:

            if "empty vocabulary" in str(exc):

                return SimilarProductsResponse(
                    product_id=product_id,
                    count=0,
                    items=[],
                )

            raise

        selected_index = product_to_index[
                    product_id
                ]

        selected_vector = tfidf_matrix[
            selected_index
        ]

        # Calculate similarity scores

        similarities = cosine_similarity(
            selected_vector,
            tfidf_matrix,
        ).ravel()

        # Exclude the currently selected product

        similarities[selected_index] = -1.0

        # Sort by descending similarity

        ranked_indices = np.argsort(
            -similarities,
            kind="stable",
        )

        # Exclude unrelated products

        MIN_SIMILARITY = 0.05

        ranked_indices = ranked_indices[
            similarities[ranked_indices] >= MIN_SIMILARITY
        ]

        # Retrieve top K product IDs

        recommended_ids = [
            catalogue[index].id
            for index in ranked_indices[:limit]
        ]

        # Fetch complete product information

        products = self.repository.get_by_ids(
            recommended_ids
        )

        return SimilarProductsResponse(
            product_id=product_id,
            strategy="content_based",
            count=len(products),
            items=products,
        )