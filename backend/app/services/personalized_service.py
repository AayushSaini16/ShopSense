import re

import numpy as np

from sklearn.metrics.pairwise import (
    cosine_similarity,
)

from sqlalchemy.orm import Session

from app.repositories.interaction_repository import (
    InteractionRepository,
)

from app.services.recommendation_service import (
    RecommendationService,
    build_tfidf_matrix,
)

from app.schemas.recommendation import (
    PersonalizedProductsResponse,
)


class PersonalizedRecommendationService:

    def __init__(self, db: Session):

        self.db = db

        self.interactions = (
            InteractionRepository(db)
        )

        self.recommendations = (
            RecommendationService(db)
        )

        self.products = (
            self.recommendations.repository
        )

    def popular_fallback(
        self,
        limit: int,
    ) -> PersonalizedProductsResponse:

        response = self.products.get_products(
            sort_by="popular",
            limit=limit,
            offset=0,
        )

        return PersonalizedProductsResponse(
            strategy="popularity",
            count=len(response.items),
            items=response.items,
        )

    def recommend(
        self,
        user_id: int,
        limit: int = 8,
    ) -> PersonalizedProductsResponse:

        # Step 1: Retrieve customer preferences

        preferences = (
            self.interactions.get_user_preferences(
                user_id=user_id,
                limit=50,
            )
        )

        # Step 2: Handle new customers

        if not preferences:

            return self.popular_fallback(limit)

        # Step 3: Retrieve active catalogue

        catalogue = (
            self.recommendations.get_catalogue()
        )

        if not catalogue:

            return PersonalizedProductsResponse(
                strategy="empty_catalogue",
                count=0,
                items=[],
            )

        product_to_index = {
            product.id: index
            for index, product in enumerate(
                catalogue
            )
        }

        # Step 4: Create textual features

        descriptions = tuple(
            self.recommendations.create_product_text(
                product
            )
            for product in catalogue
        )

        if not any(
            re.search(r"\w\w+", text)
            for text in descriptions
        ):

            return self.popular_fallback(limit)

        # Step 5: Reuse cached TF-IDF matrix

        try:

            matrix = build_tfidf_matrix(
                descriptions
            )

        except ValueError as exc:

            if "empty vocabulary" in str(exc):

                return self.popular_fallback(
                    limit
                )

            raise

        preference_indices = []

        preference_weights = []

        # Step 6: Map interactions to vectors

        for preference in preferences:

            index = product_to_index.get(
                preference.product_id
            )

            if index is not None:

                preference_indices.append(
                    index
                )

                preference_weights.append(
                    preference.weight
                )

        if not preference_indices:

            return self.popular_fallback(limit)

        weights = np.asarray(
            preference_weights,
            dtype=np.float32,
        )

        # Step 7: Normalize weights

        weights = weights / weights.sum()

        # Step 8: Build weighted user profile

        selected_vectors = matrix[
            preference_indices
        ]

        user_profile = np.asarray(
            selected_vectors.T @ weights
        ).reshape(1, -1)

        # Step 9: Calculate cosine similarities

        similarities = cosine_similarity(
            user_profile,
            matrix,
        ).ravel()

        # Step 10: Exclude profile products

        similarities[preference_indices] = -1.0

        # Step 11: Rank remaining products

        ranked_indices = np.argsort(
            -similarities,
            kind="stable",
        )

        ranked_indices = ranked_indices[
            similarities[ranked_indices] >= 0.05
        ]

        recommended_ids = [
            catalogue[index].id
            for index in ranked_indices[:limit]
        ]

        # Step 12: Fallback if no matches exist

        if not recommended_ids:

            popular = self.products.get_products(
                sort_by="popular",
                limit=limit + len(preference_indices),
                offset=0,
            )

            excluded_ids = {
                catalogue[index].id
                for index in preference_indices
            }

            items = [
                product
                for product in popular.items
                if product.id not in excluded_ids
            ][:limit]

            return PersonalizedProductsResponse(
                strategy="popularity_fallback",
                count=len(items),
                items=items,
            )

        # Step 13: Retrieve complete product details

        products = self.products.get_by_ids(
            recommended_ids
        )

        return PersonalizedProductsResponse(
            strategy="weighted_content_based",
            count=len(products),
            items=products,
        )