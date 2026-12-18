import json

from functools import lru_cache
from pathlib import Path

import numpy as np

from scipy.sparse import load_npz

from sklearn.metrics.pairwise import (
    cosine_similarity,
)


ARTIFACT_DIR = (
    Path(__file__).resolve().parent.parent
    / "ml_artifacts"
)


class RecommendationLabEngine:

    def __init__(self):

        self.load_artifacts()

    def load_json(self, filename):

        with open(
            ARTIFACT_DIR / filename,
            "r",
            encoding="utf-8",
        ) as file:

            return json.load(file)

    def load_artifacts(self):

        with np.load(
            ARTIFACT_DIR / "embeddings.npz",
            allow_pickle=False,
        ) as data:

            self.user_embeddings = (
                data["user_embeddings"]
            )

            self.product_embeddings = (
                data["product_embeddings"]
            )

            self.popularity_scores = (
                data["popularity_scores"]
            )

            self.product_ids = (
                data["product_ids"]
            )

        self.tfidf_matrix = load_npz(
            ARTIFACT_DIR / "tfidf_matrix.npz"
        ).tocsr()

        self.interaction_matrix = load_npz(
            ARTIFACT_DIR / "interactions.npz"
        ).tocsr()

        self.products = self.load_json(
            "products.json"
        )

        self.profiles = self.load_json(
            "profiles.json"
        )

        self.statistics = self.load_json(
            "statistics.json"
        )

        self.evaluation = self.load_json(
            "evaluation.json"
        )

        self.profile_map = {
            profile["profile_id"]: profile
            for profile in self.profiles
        }

        self.validate_artifacts()

    def validate_artifacts(self):

        users, products = (
            self.interaction_matrix.shape
        )

        if self.user_embeddings.shape[0] != users:

            raise ValueError(
                "Customer embedding mismatch"
            )

        if self.product_embeddings.shape[0] != products:

            raise ValueError(
                "Product embedding mismatch"
            )

        if self.tfidf_matrix.shape[0] != products:

            raise ValueError(
                "TF-IDF matrix mismatch"
            )

        if len(self.product_ids) != products:

            raise ValueError(
                "Product ID mismatch"
            )

        if len(self.popularity_scores) != products:

            raise ValueError(
                "Popularity score mismatch"
            )

        if (
            self.user_embeddings.shape[1]
            != self.product_embeddings.shape[1]
        ):

            raise ValueError(
                "Latent dimensions mismatch"
            )

        if set(self.product_ids) != set(self.products):

            raise ValueError(
                "Product metadata mismatch"
            )

        if len(self.profile_map) != len(self.profiles):

            raise ValueError(
                "Duplicate demo profiles"
            )

        for profile in self.profiles:

            row = profile["row_index"]

            if not 0 <= row < users:

                raise ValueError(
                    "Invalid profile index"
                )

            if (
                self.interaction_matrix.getrow(row).nnz
                != profile["history_size"]
            ):

                raise ValueError(
                    "Profile history mismatch"
                )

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

    def get_profiles(self):

        return [
            {
                "profile_id": profile["profile_id"],

                "name": (
                    f"Customer {profile['profile_id']:02d}"
                ),

                "history_size": profile["history_size"],
            }

            for profile in self.profiles
        ]

    def get_profile(self, profile_id):

        profile = self.profile_map.get(
            profile_id
        )

        if profile is None:

            raise KeyError(
                "Customer profile not found"
            )

        return profile

    def get_history(self, profile_id):

        profile = self.get_profile(profile_id)

        row = profile["row_index"]

        purchased_indices = (
            self.interaction_matrix
            .getrow(row)
            .indices
        )

        items = []

        for index in purchased_indices:

            product_id = str(
                self.product_ids[index]
            )

            items.append({
                "product_id": product_id,

                "description": self.products[
                    product_id
                ],
            })

        return {
            "profile_id": profile_id,
            "count": len(items),
            "items": items,
        }

    def calculate_scores(self, profile_id):

        profile = self.get_profile(profile_id)

        row = profile["row_index"]

        purchased_indices = (
            self.interaction_matrix
            .getrow(row)
            .indices
        )

        # Collaborative filtering

        user_vector = self.user_embeddings[row]

        collaborative_scores = self.normalize(
            self.product_embeddings @ user_vector
        )

        # Content-based filtering

        if len(purchased_indices) > 0:

            purchased_vectors = (
                self.tfidf_matrix[
                    purchased_indices
                ]
            )

            user_profile = np.asarray(
                purchased_vectors.mean(axis=0),
                dtype=np.float32,
            )

            content_scores = self.normalize(
                cosine_similarity(
                    user_profile,
                    self.tfidf_matrix,
                ).ravel()
            )

        else:

            content_scores = np.zeros(
                len(self.product_ids),
                dtype=np.float32,
            )

        # Popularity-based filtering

        popularity_scores = self.popularity_scores

        # Dynamic hybrid weighting

        weights = self.get_weights(
            len(purchased_indices)
        )

        hybrid_scores = (
            weights["collaborative"]
            * collaborative_scores

            + weights["content"]
            * content_scores

            + weights["popularity"]
            * popularity_scores
        )

        return {
            "collaborative": collaborative_scores,
            "content": content_scores,
            "popularity": popularity_scores,
            "hybrid": hybrid_scores,
            "weights": weights,
            "purchased_indices": purchased_indices,
        }

    def rank_products(
        self,
        components,
        algorithm,
        k,
    ):

        scores = components[algorithm].copy()

        purchased_indices = components[
            "purchased_indices"
        ]

        scores[purchased_indices] = -np.inf

        ranked_indices = np.argsort(
            -scores,
            kind="stable",
        )

        ranked_indices = ranked_indices[
            np.isfinite(scores[ranked_indices])
        ]

        top_indices = ranked_indices[:k]

        items = []

        for rank, index in enumerate(
            top_indices,
            start=1,
        ):

            product_id = str(
                self.product_ids[index]
            )

            items.append({
                "rank": rank,

                "product_id": product_id,

                "description": self.products[
                    product_id
                ],

                "score": round(
                    float(scores[index]),
                    6,
                ),

                "collaborative_score": round(
                    float(
                        components["collaborative"][index]
                    ),
                    6,
                ),

                "content_score": round(
                    float(
                        components["content"][index]
                    ),
                    6,
                ),

                "popularity_score": round(
                    float(
                        components["popularity"][index]
                    ),
                    6,
                ),
            })

        return items

    def recommend(
        self,
        profile_id,
        algorithm="hybrid",
        k=10,
    ):

        components = self.calculate_scores(
            profile_id
        )

        items = self.rank_products(
            components,
            algorithm,
            k,
        )

        return {
            "profile_id": profile_id,

            "algorithm": algorithm,

            "history_size": len(
                components["purchased_indices"]
            ),

            "weights": (
                components["weights"]
                if algorithm == "hybrid"
                else None
            ),

            "count": len(items),

            "items": items,
        }

    def compare(self, profile_id, k=5):

        components = self.calculate_scores(
            profile_id
        )

        algorithms = [
            "popularity",
            "content",
            "collaborative",
            "hybrid",
        ]

        results = {}

        for algorithm in algorithms:

            results[algorithm] = self.rank_products(
                components,
                algorithm,
                k,
            )

        return {
            "profile_id": profile_id,

            "history_size": len(
                components["purchased_indices"]
            ),

            "weights": components["weights"],

            "recommendations": results,
        }


@lru_cache(maxsize=1)
def get_lab_engine():

    return RecommendationLabEngine()