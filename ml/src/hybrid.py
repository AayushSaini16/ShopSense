from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.metrics.pairwise import cosine_similarity

from popularity import PopularityRecommender
from content_based import ContentBasedRecommender
from collaborative import CollaborativeRecommender


BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models"


class HybridRecommender:

    def __init__(self):

        self.popularity = None

        self.content = None

        self.collaborative = None

        self.product_ids = None

        self.product_to_index = {}

        self.product_descriptions = {}

        self.popularity_scores = None

        self.content_indices = None

    def load_models(self):

        print("Loading recommendation models...")

        self.popularity = (
            PopularityRecommender()
            .load(MODEL_DIR / "popularity.joblib")
        )

        self.content = (
            ContentBasedRecommender()
            .load(MODEL_DIR / "content_based.joblib")
        )

        self.collaborative = (
            CollaborativeRecommender()
            .load(MODEL_DIR / "collaborative.joblib")
        )

        # Use a common product ordering

        self.product_ids = (
            self.collaborative.product_ids.copy()
        )

        self.product_to_index = {
            product_id: index
            for index, product_id in enumerate(
                self.product_ids
            )
        }

        self.product_descriptions = (
            self.collaborative.product_descriptions
        )

        # Validate product IDs across models

        collaborative_ids = set(self.product_ids)

        content_ids = set(
            self.content.product_to_index
        )

        popularity_ids = set(
            self.popularity.rankings["StockCode"]
        )

        if not (
            collaborative_ids
            == content_ids
            == popularity_ids
        ):

            raise ValueError(
                "Product catalogues do not match."
            )

        # Align content matrix rows

        self.content_indices = np.array([
            self.content.product_to_index[product_id]
            for product_id in self.product_ids
        ])

        # Align popularity scores

        popularity_lookup = (
            self.popularity.rankings
            .set_index("StockCode")["unique_customers"]
        )

        raw_popularity = (
            popularity_lookup
            .reindex(self.product_ids)
            .to_numpy(dtype=np.float32)
        )

        self.popularity_scores = self.normalize(
            raw_popularity
        )

        print("All models loaded successfully.")

        print(
            f"Total products: {len(self.product_ids):,}"
        )

        return self

    @staticmethod
    def normalize(scores):

        scores = np.asarray(
            scores,
            dtype=np.float32,
        )

        minimum = scores.min()

        maximum = scores.max()

        if maximum == minimum:

            return np.zeros_like(scores)

        return (
            (scores - minimum)
            / (maximum - minimum)
        )

    @staticmethod
    def get_weights(history_size):

        if history_size == 0:

            return {
                "collaborative": 0.0,
                "content": 0.0,
                "popularity": 1.0,
            }

        if history_size < 5:

            return {
                "collaborative": 0.20,
                "content": 0.50,
                "popularity": 0.30,
            }

        if history_size < 20:

            return {
                "collaborative": 0.45,
                "content": 0.40,
                "popularity": 0.15,
            }

        return {
            "collaborative": 0.60,
            "content": 0.30,
            "popularity": 0.10,
        }

    def get_content_scores(self, purchased_ids):

        if len(purchased_ids) == 0:

            return np.zeros(
                len(self.product_ids),
                dtype=np.float32,
            )

        # Find TF-IDF rows for purchased products

        purchased_indices = [
            self.content.product_to_index[product_id]
            for product_id in purchased_ids
        ]

        purchased_vectors = (
            self.content.tfidf_matrix[
                purchased_indices
            ]
        )

        # Create a customer interest profile

        user_profile = np.asarray(
            purchased_vectors.mean(axis=0),
            dtype=np.float32,
        )

        # Compare customer profile with all products

        similarities = cosine_similarity(
            user_profile,
            self.content.tfidf_matrix,
        ).ravel()

        # Align with collaborative product ordering

        similarities = similarities[
            self.content_indices
        ]

        return self.normalize(similarities)

    def get_collaborative_scores(self, user_id):

        raw_scores = (
            self.collaborative.get_scores(user_id)
        )

        return self.normalize(raw_scores)

    def get_score_components(self, user_id=None):

        if self.collaborative is None:

            raise RuntimeError(
                "Load recommendation models first."
            )

        known_user = (
            user_id is not None
            and int(user_id)
            in self.collaborative.user_to_index
        )

        if known_user:

            user_id = int(user_id)

            purchased_ids = (
                self.collaborative
                .get_purchased_products(user_id)
            )

            collaborative_scores = (
                self.get_collaborative_scores(
                    user_id
                )
            )

            content_scores = (
                self.get_content_scores(
                    purchased_ids
                )
            )

        else:

            purchased_ids = []

            collaborative_scores = np.zeros(
                len(self.product_ids),
                dtype=np.float32,
            )

            content_scores = np.zeros(
                len(self.product_ids),
                dtype=np.float32,
            )

        weights = self.get_weights(
            len(purchased_ids)
        )

        hybrid_scores = (
            weights["collaborative"]
            * collaborative_scores

            + weights["content"]
            * content_scores

            + weights["popularity"]
            * self.popularity_scores
        )

        return {
            "collaborative": collaborative_scores,
            "content": content_scores,
            "popularity": self.popularity_scores,
            "hybrid": hybrid_scores,
            "purchased_ids": purchased_ids,
            "weights": weights,
        }

    def recommend(
        self,
        user_id=None,
        k=10,
        exclude_purchased=True,
        return_details=False,
    ):

        if k <= 0:

            raise ValueError(
                "k must be positive."
            )

        components = self.get_score_components(
            user_id
        )

        scores = components["hybrid"].copy()

        purchased_ids = components[
            "purchased_ids"
        ]

        # Exclude previously purchased products

        if exclude_purchased:

            excluded_indices = [
                self.product_to_index[product_id]
                for product_id in purchased_ids
            ]

            scores[excluded_indices] = -np.inf

        # Rank products

        ranked_indices = np.argsort(
            -scores,
            kind="stable",
        )

        ranked_indices = ranked_indices[
            np.isfinite(scores[ranked_indices])
        ]

        top_indices = ranked_indices[:k]

        recommended_ids = (
            self.product_ids[top_indices]
        )

        recommendations = pd.DataFrame({
            "StockCode": recommended_ids,

            "Description": [
                self.product_descriptions.get(
                    product_id,
                    "Unknown",
                )
                for product_id in recommended_ids
            ],

            "hybrid_score": scores[top_indices],
        })

        if return_details:

            recommendations["cf_score"] = (
                components["collaborative"][
                    top_indices
                ]
            )

            recommendations["content_score"] = (
                components["content"][top_indices]
            )

            recommendations["popularity_score"] = (
                components["popularity"][
                    top_indices
                ]
            )

        return recommendations

    def recommend_for_product(self, text, k=5):

        return self.content.recommend_from_text(
            text,
            k=k,
        )


def main():

    model = HybridRecommender().load_models()

    # Select different customer activity levels

    history_sizes = np.diff(
        model.collaborative.interaction_matrix.indptr
    )

    low_history_users = (
        model.collaborative.user_ids[
            (history_sizes >= 1)
            & (history_sizes < 5)
        ]
    )

    medium_history_users = (
        model.collaborative.user_ids[
            (history_sizes >= 5)
            & (history_sizes < 20)
        ]
    )

    test_users = [
        16650,
        12577,
        14779,
    ]

    if len(low_history_users) > 0:

        test_users.append(
            int(low_history_users[0])
        )

    if len(medium_history_users) > 0:

        test_users.append(
            int(medium_history_users[0])
        )

    for user_id in test_users:

        print("\n" + "=" * 90)

        print(f"CUSTOMER ID: {user_id}")

        print("=" * 90)

        purchased = (
            model.collaborative
            .get_purchased_products(user_id)
        )

        weights = model.get_weights(
            len(purchased)
        )

        print(
            f"Purchase history: "
            f"{len(purchased)} products"
        )

        print(f"Model weights: {weights}")

        recommendations = model.recommend(
            user_id=user_id,
            k=10,
            return_details=True,
        )

        print("\nHybrid recommendations:\n")

        print(
            recommendations.round(4)
            .to_string(index=False)
        )

        # Validate recommendations

        assert recommendations[
            "StockCode"
        ].is_unique

        assert set(
            recommendations["StockCode"]
        ).isdisjoint(set(purchased))

        assert recommendations[
            "hybrid_score"
        ].is_monotonic_decreasing

        assert np.isclose(
            sum(weights.values()),
            1.0,
        )

        assert np.all(
            np.isfinite(
                recommendations["hybrid_score"]
            )
        )

        print("\nRecommendation checks passed.")

    # New customer test

    print("\n" + "=" * 90)

    print("COLD START: NEW CUSTOMER")

    print("=" * 90)

    cold_start = model.recommend(
        user_id=None,
        k=10,
        return_details=True,
    )

    print(
        cold_start.round(4)
        .to_string(index=False)
    )

    assert np.allclose(
        cold_start["hybrid_score"],
        cold_start["popularity_score"],
    )

    # Unknown customer fallback

    unknown_customer = model.recommend(
        user_id=-1,
        k=10,
        return_details=True,
    )

    pd.testing.assert_frame_equal(
        cold_start,
        unknown_customer,
    )

    print("\nCold-start customer test passed.")

    # New product description test

    print("\n" + "=" * 90)

    print("COLD START: NEW PRODUCT DESCRIPTION")

    print("=" * 90)

    new_product = "white wooden heart decoration"

    similar_products = (
        model.recommend_for_product(
            new_product,
            k=5,
        )
    )

    print(f"\nProduct: {new_product}\n")

    print(
        similar_products.round(4)
        .to_string(index=False)
    )

    assert not similar_products.empty

    assert (
        similar_products["similarity_score"] > 0
    ).all()

    print("\nNew product description test passed.")

    print(
        "\nHybrid recommendation pipeline "
        "completed successfully."
    )


if __name__ == "__main__":

    main()