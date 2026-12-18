from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from scipy.sparse import csr_matrix
from sklearn.decomposition import TruncatedSVD


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = (
    BASE_DIR / "data" / "processed" / "train.csv"
)

MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = MODEL_DIR / "collaborative.joblib"


class CollaborativeRecommender:

    def __init__(self, n_components=64):

        self.n_components = n_components

        self.svd = TruncatedSVD(
            n_components=n_components,
            algorithm="randomized",
            n_iter=10,
            random_state=42,
        )

        self.user_to_index = {}

        self.product_to_index = {}

        self.user_ids = None

        self.product_ids = None

        self.interaction_matrix = None

        self.user_embeddings = None

        self.product_embeddings = None

        self.product_descriptions = {}

    def create_interaction_matrix(self, df):

        print("Creating interaction matrix...")

        df = df.copy()

        df["StockCode"] = (
            df["StockCode"].astype(str)
        )

        df["CustomerID"] = (
            df["CustomerID"].astype(int)
        )

        # Count distinct purchase occasions

        interactions = (
            df.groupby(
                ["CustomerID", "StockCode"]
            )["InvoiceNo"]
            .nunique()
            .reset_index(name="frequency")
        )

        self.user_ids = np.sort(
            interactions["CustomerID"].unique()
        )

        self.product_ids = np.sort(
            interactions["StockCode"].unique()
        )

        # Customer ID mapping

        self.user_to_index = {
            int(user_id): index
            for index, user_id in enumerate(
                self.user_ids
            )
        }

        # Product ID mapping

        self.product_to_index = {
            product_id: index
            for index, product_id in enumerate(
                self.product_ids
            )
        }

        rows = interactions["CustomerID"].map(
            self.user_to_index
        ).to_numpy()

        columns = interactions["StockCode"].map(
            self.product_to_index
        ).to_numpy()

        # Log-scaled implicit feedback

        values = np.log1p(
            interactions["frequency"].to_numpy()
        ).astype(np.float32)

        # Create sparse matrix

        self.interaction_matrix = csr_matrix(
            (values, (rows, columns)),
            shape=(
                len(self.user_ids),
                len(self.product_ids),
            ),
            dtype=np.float32,
        )

        self.product_descriptions = (
            df.groupby("StockCode")["Description"]
            .last()
            .to_dict()
        )

        print(
            f"Matrix shape: "
            f"{self.interaction_matrix.shape}"
        )

        print(
            f"Non-zero interactions: "
            f"{self.interaction_matrix.nnz:,}"
        )

        total_entries = (
            self.interaction_matrix.shape[0]
            * self.interaction_matrix.shape[1]
        )

        sparsity = (
            1 - self.interaction_matrix.nnz
            / total_entries
        ) * 100

        print(f"Matrix sparsity: {sparsity:.2f}%")

        return self.interaction_matrix

    def fit(self, df):

        matrix = self.create_interaction_matrix(df)

        if self.n_components >= min(matrix.shape):

            raise ValueError(
                "Number of components must be smaller "
                "than both matrix dimensions."
            )

        print("\nTraining Truncated SVD model...")

        self.user_embeddings = (
            self.svd.fit_transform(matrix)
        )

        self.product_embeddings = (
            self.svd.components_.T
        )

        explained_variance = (
            self.svd.explained_variance_ratio_.sum()
        )

        print(
            f"User embeddings shape: "
            f"{self.user_embeddings.shape}"
        )

        print(
            f"Product embeddings shape: "
            f"{self.product_embeddings.shape}"
        )

        print(
            f"Explained variance ratio: "
            f"{explained_variance:.4f}"
        )

        print(
            f"Explained variance percentage: "
            f"{explained_variance * 100:.2f}%"
        )

        print("\nModel trained successfully.")

        return self

    def get_purchased_products(self, user_id):

        user_id = int(user_id)

        if user_id not in self.user_to_index:

            raise ValueError(
                f"Unknown customer: {user_id}"
            )

        user_index = self.user_to_index[user_id]

        purchased_indices = (
            self.interaction_matrix
            .getrow(user_index)
            .indices
        )

        return self.product_ids[purchased_indices]

    def get_scores(self, user_id):

        if self.user_embeddings is None:

            raise ValueError(
                "Model must be trained first."
            )

        user_id = int(user_id)

        if user_id not in self.user_to_index:

            raise ValueError(
                f"Unknown customer: {user_id}"
            )

        user_index = self.user_to_index[user_id]

        user_vector = self.user_embeddings[
            user_index
        ]

        scores = (
            self.product_embeddings @ user_vector
        )

        return scores

    def recommend(
        self,
        user_id,
        k=10,
        exclude_purchased=True,
    ):

        if k <= 0:

            raise ValueError(
                "k must be positive."
            )

        user_id = int(user_id)

        scores = self.get_scores(user_id)

        user_index = self.user_to_index[user_id]

        # Remove previously purchased products

        if exclude_purchased:

            purchased_indices = (
                self.interaction_matrix
                .getrow(user_index)
                .indices
            )

            scores[purchased_indices] = -np.inf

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

            "preference_score": scores[top_indices],
        })

        return recommendations

    def save(self, path):

        if self.user_embeddings is None:

            raise ValueError(
                "Model has not been trained."
            )

        model_data = {
            "n_components": self.n_components,
            "svd": self.svd,
            "user_to_index": self.user_to_index,
            "product_to_index": self.product_to_index,
            "user_ids": self.user_ids,
            "product_ids": self.product_ids,
            "interaction_matrix": self.interaction_matrix,
            "user_embeddings": self.user_embeddings,
            "product_embeddings": self.product_embeddings,
            "product_descriptions": self.product_descriptions,
        }

        joblib.dump(
            model_data,
            path,
            compress=3,
        )

        print(f"\nModel saved to: {path}")

    def load(self, path):

        model_data = joblib.load(path)

        self.n_components = model_data["n_components"]

        self.svd = model_data["svd"]

        self.user_to_index = model_data["user_to_index"]

        self.product_to_index = (
            model_data["product_to_index"]
        )

        self.user_ids = model_data["user_ids"]

        self.product_ids = model_data["product_ids"]

        self.interaction_matrix = (
            model_data["interaction_matrix"]
        )

        self.user_embeddings = (
            model_data["user_embeddings"]
        )

        self.product_embeddings = (
            model_data["product_embeddings"]
        )

        self.product_descriptions = (
            model_data["product_descriptions"]
        )

        return self


def main():

    print("Loading training dataset...")

    df = pd.read_csv(
        DATA_PATH,
        dtype={
            "StockCode": str,
            "InvoiceNo": str,
        },
    )

    model = CollaborativeRecommender(
        n_components=64
    )

    model.fit(df)

    # Select customers with sufficient history

    customer_activity = (
        df.groupby("CustomerID")["StockCode"]
        .nunique()
    )

    eligible_customers = customer_activity[
        customer_activity >= 20
    ]

    sample_users = (
        eligible_customers
        .sample(n=3, random_state=42)
        .index
        .tolist()
    )

    for user_id in sample_users:

        print("\n" + "=" * 70)

        print(f"CUSTOMER ID: {user_id}")

        print("=" * 70)

        purchased = model.get_purchased_products(
            user_id
        )

        print(
            f"\nPreviously purchased products: "
            f"{len(purchased)}"
        )

        print("\nSample purchase history:")

        for product_id in purchased[:5]:

            print(
                f"- {model.product_descriptions[product_id]}"
            )

        recommendations = model.recommend(
            user_id,
            k=10,
        )

        print("\nPersonalized recommendations:\n")

        print(
            recommendations.to_string(index=False)
        )

        # Verify recommendation correctness

        recommended_ids = set(
            recommendations["StockCode"]
        )

        purchased_ids = set(purchased)

        assert recommended_ids.isdisjoint(
            purchased_ids
        )

        assert recommendations[
            "StockCode"
        ].is_unique

        assert recommendations[
            "preference_score"
        ].is_monotonic_decreasing

        print("\nRecommendation checks passed.")

    # Save model

    model.save(MODEL_PATH)

    # Reload and verify

    loaded_model = (
        CollaborativeRecommender()
        .load(MODEL_PATH)
    )

    original_results = model.recommend(
        sample_users[0]
    )

    loaded_results = loaded_model.recommend(
        sample_users[0]
    )

    pd.testing.assert_frame_equal(
        original_results,
        loaded_results,
    )

    print("\nModel serialization test passed.")

    print(
        "\nCollaborative filtering pipeline "
        "completed successfully."
    )


if __name__ == "__main__":
    main()