import json

from time import perf_counter

import numpy as np

from hybrid import HybridRecommender


class RecommendationEngine:

    def __init__(self):

        self.model = HybridRecommender()

        self.is_loaded = False

    def load(self):

        if self.is_loaded:
            return self

        print("Initializing recommendation engine...")

        start_time = perf_counter()

        self.model.load_models()

        self.is_loaded = True

        elapsed = perf_counter() - start_time

        print(
            f"Engine loaded in {elapsed:.3f} seconds."
        )

        return self

    def validate_request(self, k):

        if not self.is_loaded:

            raise RuntimeError(
                "Recommendation engine is not loaded."
            )

        if not isinstance(k, int) or isinstance(k, bool):

            raise ValueError(
                "k must be an integer."
            )

        if not 1 <= k <= 100:

            raise ValueError(
                "k must be between 1 and 100."
            )

    def personalized(self, user_id=None, k=10):

        self.validate_request(k)

        if user_id is not None:

            user_id = int(user_id)

        known_user = (
            user_id is not None
            and user_id
            in self.model.collaborative.user_to_index
        )

        recommendations = self.model.recommend(
            user_id=user_id,
            k=k,
            exclude_purchased=True,
        )

        items = [
            {
                "product_id": str(row.StockCode),

                "description": str(row.Description),

                "score": round(
                    float(row.hybrid_score),
                    6,
                ),
            }
            for row in recommendations.itertuples(
                index=False
            )
        ]

        return {
            "user_id": user_id,

            "strategy": (
                "hybrid" if known_user
                else "popularity"
            ),

            "count": len(items),

            "items": items,
        }

    def similar_products(self, product_id, k=5):

        self.validate_request(k)

        recommendations = (
            self.model.content.recommend(
                product_id=str(product_id),
                k=k,
            )
        )

        items = [
            {
                "product_id": str(row.StockCode),

                "description": str(row.Description),

                "score": round(
                    float(row.similarity_score),
                    6,
                ),
            }
            for row in recommendations.itertuples(
                index=False
            )
        ]

        return {
            "product_id": str(product_id),
            "strategy": "content_based",
            "count": len(items),
            "items": items,
        }

    def popular_products(self, k=10):

        self.validate_request(k)

        recommendations = (
            self.model.popularity.recommend(k=k)
        )

        items = [
            {
                "product_id": str(row.StockCode),

                "description": str(row.description),

                "unique_customers": int(
                    row.unique_customers
                ),
            }
            for row in recommendations.itertuples(
                index=False
            )
        ]

        return {
            "strategy": "popularity",
            "count": len(items),
            "items": items,
        }

    def recommend_from_text(self, text, k=5):

        self.validate_request(k)

        recommendations = (
            self.model.recommend_for_product(
                text=text,
                k=k,
            )
        )

        items = [
            {
                "product_id": str(row.StockCode),

                "description": str(row.Description),

                "score": round(
                    float(row.similarity_score),
                    6,
                ),
            }
            for row in recommendations.itertuples(
                index=False
            )
        ]

        return {
            "query": text,
            "strategy": "text_similarity",
            "count": len(items),
            "items": items,
        }


def benchmark(engine, requests=200):

    user_ids = (
        engine.model.collaborative.user_ids
    )

    rng = np.random.default_rng(42)

    sampled_users = rng.choice(
        user_ids,
        size=requests,
        replace=True,
    )

    # Warm-up requests

    for user_id in sampled_users[:10]:

        engine.personalized(
            int(user_id),
            k=10,
        )

    response_times = []

    for user_id in sampled_users:

        start_time = perf_counter()

        engine.personalized(
            int(user_id),
            k=10,
        )

        elapsed = (
            perf_counter() - start_time
        ) * 1000

        response_times.append(elapsed)

    benchmark_results = {
        "requests": requests,

        "mean_latency_ms": round(
            float(np.mean(response_times)),
            3,
        ),

        "median_latency_ms": round(
            float(np.median(response_times)),
            3,
        ),

        "p95_latency_ms": round(
            float(np.percentile(response_times, 95)),
            3,
        ),

        "p99_latency_ms": round(
            float(np.percentile(response_times, 99)),
            3,
        ),

        "minimum_latency_ms": round(
            float(np.min(response_times)),
            3,
        ),

        "maximum_latency_ms": round(
            float(np.max(response_times)),
            3,
        ),
    }

    return benchmark_results


def main():

    engine = RecommendationEngine().load()

    print("\n===== PERSONALIZED =====")

    print(
        json.dumps(
            engine.personalized(
                user_id=16650,
                k=5,
            ),
            indent=2,
        )
    )

    print("\n===== SIMILAR PRODUCTS =====")

    print(
        json.dumps(
            engine.similar_products(
                product_id="85123A",
                k=5,
            ),
            indent=2,
        )
    )

    print("\n===== POPULAR PRODUCTS =====")

    print(
        json.dumps(
            engine.popular_products(k=5),
            indent=2,
        )
    )

    print("\n===== NEW CUSTOMER =====")

    print(
        json.dumps(
            engine.personalized(
                user_id=None,
                k=5,
            ),
            indent=2,
        )
    )

    print("\n===== TEXT RECOMMENDATIONS =====")

    print(
        json.dumps(
            engine.recommend_from_text(
                text="wooden heart decoration",
                k=5,
            ),
            indent=2,
        )
    )

    print("\n===== INFERENCE BENCHMARK =====")

    results = benchmark(
        engine,
        requests=200,
    )

    print(
        json.dumps(
            results,
            indent=2,
        )
    )

    print("\nInference pipeline completed successfully.")


if __name__ == "__main__":

    main()