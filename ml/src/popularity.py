from pathlib import Path

import pandas as pd
import joblib


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "train.csv"

MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)


class PopularityRecommender:

    def __init__(self):

        self.rankings = None

    def fit(self, df):

        popularity = (
            df.groupby("StockCode")
            .agg(
                unique_customers=("CustomerID", "nunique"),
                total_orders=("InvoiceNo", "nunique"),
                description=("Description", "last"),
            )
            .reset_index()
        )

        popularity = popularity.sort_values(
            by=[
                "unique_customers",
                "total_orders",
                "StockCode",
            ],
            ascending=[False, False, True],
        ).reset_index(drop=True)

        self.rankings = popularity

        return self

    def recommend(self, k=10, exclude_items=None):

        if self.rankings is None:

            raise ValueError(
                "Model must be fitted before recommending."
            )

        if k <= 0:

            raise ValueError("k must be positive.")

        recommendations = self.rankings

        if exclude_items is not None:

            recommendations = recommendations[
                ~recommendations["StockCode"].isin(
                    exclude_items
                )
            ]

        return recommendations.head(k).copy()

    def save(self, path):

        if self.rankings is None:

            raise ValueError("Model has not been trained.")

        joblib.dump(self.rankings, path)

    def load(self, path):

        self.rankings = joblib.load(path)

        return self


def main():

    print("Loading training dataset...")

    df = pd.read_csv(
        DATA_PATH,
        dtype={"StockCode": str},
    )

    model = PopularityRecommender()

    model.fit(df)

    recommendations = model.recommend(k=10)

    print("\n===== TOP 10 RECOMMENDATIONS =====")

    print(recommendations.to_string(index=False))

    model.save(
        MODEL_DIR / "popularity.joblib"
    )

    print("\nPopularity model saved successfully.")


if __name__ == "__main__":
    main()