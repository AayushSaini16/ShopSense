from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = (
    BASE_DIR / "data" / "processed" / "train.csv"
)

MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = MODEL_DIR / "content_based.joblib"


class ContentBasedRecommender:

    def __init__(self):

        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2),
            min_df=1,
            sublinear_tf=True,
            norm="l2",
            dtype=np.float32,
        )

        self.products = None

        self.tfidf_matrix = None

        self.product_to_index = {}

    def prepare_products(self, df):

        products = (
            df[["StockCode", "Description"]]
            .dropna()
            .copy()
        )

        products["StockCode"] = (
            products["StockCode"].astype(str)
        )

        products["Description"] = (
            products["Description"]
            .astype(str)
            .str.lower()
            .str.strip()
        )

        products = products[
            products["Description"] != ""
        ]

        products = (
            products
            .drop_duplicates(
                subset="StockCode",
                keep="last",
            )
            .sort_values("StockCode")
            .reset_index(drop=True)
        )

        if products.empty:

            raise ValueError("No valid products found.")

        return products

    def fit(self, df):

        print("Preparing product catalogue...")

        self.products = self.prepare_products(df)

        print("Generating TF-IDF vectors...")

        self.tfidf_matrix = (
            self.vectorizer.fit_transform(
                self.products["Description"]
            )
        )

        self.product_to_index = {
            code: index
            for index, code in enumerate(
                self.products["StockCode"]
            )
        }

        print(
            f"Total products: {len(self.products):,}"
        )

        print(
            f"Vocabulary size: "
            f"{len(self.vectorizer.vocabulary_):,}"
        )

        print(
            f"TF-IDF matrix shape: "
            f"{self.tfidf_matrix.shape}"
        )

        print(
            f"Non-zero values: "
            f"{self.tfidf_matrix.nnz:,}"
        )

        total_values = (
            self.tfidf_matrix.shape[0]
            * self.tfidf_matrix.shape[1]
        )

        sparsity = (
            1 - self.tfidf_matrix.nnz / total_values
        ) * 100

        print(
            f"TF-IDF matrix sparsity: "
            f"{sparsity:.2f}%"
        )

        print("Content-based model trained successfully.")

        return self

    def recommend(self, product_id, k=5):

        if self.tfidf_matrix is None:

            raise ValueError(
                "Model must be trained first."
            )

        if k <= 0:

            raise ValueError(
                "k must be positive."
            )

        product_id = str(product_id)

        if product_id not in self.product_to_index:

            raise ValueError(
                f"Product {product_id} not found."
            )

        product_index = (
            self.product_to_index[product_id]
        )

        product_vector = (
            self.tfidf_matrix[product_index]
        )

        similarities = cosine_similarity(
            product_vector,
            self.tfidf_matrix,
        ).ravel()

        # Exclude the selected product

        similarities[product_index] = -1

        # Sort products by descending similarity

        ranked_indices = np.argsort(
            -similarities,
            kind="stable",
        )

        # Remove unrelated products

        ranked_indices = ranked_indices[
            similarities[ranked_indices] > 0
        ]

        top_indices = ranked_indices[:k]

        recommendations = (
            self.products.iloc[top_indices]
            .copy()
        )

        recommendations["similarity_score"] = (
            similarities[top_indices]
        )

        return recommendations.reset_index(
            drop=True
        )

    def recommend_from_text(self, text, k=5):

        if self.tfidf_matrix is None:

            raise ValueError(
                "Model must be trained first."
            )

        if not text or not text.strip():

            raise ValueError(
                "Query cannot be empty."
            )

        if k <= 0:

            raise ValueError(
                "k must be positive."
            )

        query_vector = (
            self.vectorizer.transform([text])
        )

        similarities = cosine_similarity(
            query_vector,
            self.tfidf_matrix,
        ).ravel()

        ranked_indices = np.argsort(
            -similarities,
            kind="stable",
        )

        ranked_indices = ranked_indices[
            similarities[ranked_indices] > 0
        ]

        top_indices = ranked_indices[:k]

        recommendations = (
            self.products.iloc[top_indices]
            .copy()
        )

        recommendations["similarity_score"] = (
            similarities[top_indices]
        )

        return recommendations.reset_index(
            drop=True
        )

    def save(self, path):

        if self.tfidf_matrix is None:

            raise ValueError(
                "Model must be trained before saving."
            )

        model_data = {
            "vectorizer": self.vectorizer,
            "products": self.products,
            "tfidf_matrix": self.tfidf_matrix,
            "product_to_index": self.product_to_index,
        }

        joblib.dump(
            model_data,
            path,
            compress=3,
        )

        print(f"\nModel saved to: {path}")

    def load(self, path):

        model_data = joblib.load(path)

        self.vectorizer = model_data["vectorizer"]

        self.products = model_data["products"]

        self.tfidf_matrix = model_data["tfidf_matrix"]

        self.product_to_index = (
            model_data["product_to_index"]
        )

        return self


def main():

    print("Loading training dataset...")

    df = pd.read_csv(
        DATA_PATH,
        dtype={"StockCode": str},
    )

    model = ContentBasedRecommender()

    model.fit(df)

    test_products = [
        "22423",
        "85123A",
        "47566",
        "85099B",
    ]

    for product_id in test_products:

        product_index = (
            model.product_to_index[product_id]
        )

        product_name = (
            model.products
            .iloc[product_index]["Description"]
        )

        print("\n" + "=" * 70)

        print(f"Selected product: {product_name}")

        print(f"Product ID: {product_id}")

        print("=" * 70)

        recommendations = model.recommend(
            product_id,
            k=5,
        )

        print(
            recommendations.to_string(index=False)
        )

    print("\n" + "=" * 70)

    print("TEXT-BASED RECOMMENDATIONS")

    print("=" * 70)

    query = "red heart decoration"

    print(f"\nSearch query: {query}\n")

    results = model.recommend_from_text(
        query,
        k=5,
    )

    print(results.to_string(index=False))

    model.save(MODEL_PATH)

    # Verify saved model

    loaded_model = (
        ContentBasedRecommender()
        .load(MODEL_PATH)
    )

    original_results = model.recommend(
        "22423",
        k=5,
    )

    loaded_results = loaded_model.recommend(
        "22423",
        k=5,
    )

    pd.testing.assert_frame_equal(
        original_results,
        loaded_results,
    )

    print("\nModel serialization test passed.")


if __name__ == "__main__":
    main()