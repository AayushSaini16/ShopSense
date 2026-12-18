from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from hybrid import HybridRecommender


BASE_DIR = Path(__file__).resolve().parent.parent

TEST_PATH = (
    BASE_DIR / "data" / "processed" / "test.csv"
)

REPORTS_DIR = BASE_DIR / "reports"

REPORTS_DIR.mkdir(parents=True, exist_ok=True)

K = 10

MODEL_NAMES = [
    "Popularity",
    "Content-Based",
    "Collaborative",
    "Hybrid",
]


def precision_at_k(recommended, relevant, k):

    hits = len(
        set(recommended[:k]) & relevant
    )

    return hits / k


def recall_at_k(recommended, relevant, k):

    if not relevant:
        return 0.0

    hits = len(
        set(recommended[:k]) & relevant
    )

    return hits / len(relevant)


def hit_rate_at_k(recommended, relevant, k):

    hits = set(recommended[:k]) & relevant

    return float(len(hits) > 0)


def ndcg_at_k(recommended, relevant, k):

    dcg = 0.0

    for rank, product_id in enumerate(
        recommended[:k],
        start=1,
    ):

        if product_id in relevant:

            dcg += 1.0 / np.log2(rank + 1)

    ideal_hits = min(len(relevant), k)

    idcg = sum(
        1.0 / np.log2(rank + 1)
        for rank in range(1, ideal_hits + 1)
    )

    if idcg == 0:
        return 0.0

    return dcg / idcg


def test_metrics():

    recommended = [
        "A", "B", "C", "D", "E"
    ]

    relevant = {"B", "C", "F"}

    assert np.isclose(
        precision_at_k(
            recommended, relevant, 5
        ),
        2 / 5,
    )

    assert np.isclose(
        recall_at_k(
            recommended, relevant, 5
        ),
        2 / 3,
    )

    assert hit_rate_at_k(
        recommended, relevant, 5
    ) == 1.0

    assert np.isclose(
        ndcg_at_k(
            ["B", "C", "F"],
            relevant,
            3,
        ),
        1.0,
    )

    assert ndcg_at_k(
        ["X", "Y"],
        relevant,
        2,
    ) == 0.0

    print("Metric verification tests passed.")


def prepare_evaluation_data(model, test_df):

    print("\nPreparing evaluation dataset...")

    known_users = set(
        model.collaborative.user_to_index
    )

    known_products = set(model.product_ids)

    test_users = set(
        test_df["CustomerID"].unique()
    )

    common_users = known_users & test_users

    unknown_users = test_users - known_users

    test_products = set(
        test_df["StockCode"].unique()
    )

    unknown_products = (
        test_products - known_products
    )

    test_interactions = (
        test_df.groupby("CustomerID")["StockCode"]
        .apply(set)
        .to_dict()
    )

    evaluation_data = {}

    repeat_interactions = 0

    unavailable_interactions = 0

    for user_id in sorted(common_users):

        purchased = set(
            model.collaborative
            .get_purchased_products(user_id)
        )

        future_products = test_interactions[
            user_id
        ]

        available_products = (
            future_products & known_products
        )

        repeat_interactions += len(
            available_products & purchased
        )

        unavailable_interactions += len(
            future_products - known_products
        )

        relevant_products = (
            available_products - purchased
        )

        if relevant_products:

            evaluation_data[user_id] = (
                relevant_products
            )

    print("\n===== EVALUATION DATASET =====")

    print(f"Test rows: {len(test_df):,}")

    print(
        f"Total test customers: "
        f"{len(test_users):,}"
    )

    print(
        f"Existing customers: "
        f"{len(common_users):,}"
    )

    print(
        f"New customers excluded: "
        f"{len(unknown_users):,}"
    )

    print(
        f"New catalogue products excluded: "
        f"{len(unknown_products):,}"
    )

    print(
        f"Repeat user-product pairs excluded: "
        f"{repeat_interactions:,}"
    )

    print(
        f"Unavailable product pairs excluded: "
        f"{unavailable_interactions:,}"
    )

    print(
        f"Customers without eligible purchases: "
        f"{len(common_users) - len(evaluation_data):,}"
    )

    print(
        f"Eligible customers: "
        f"{len(evaluation_data):,}"
    )

    print(
        f"Eligible future purchases: "
        f"{sum(map(len, evaluation_data.values())):,}"
    )

    if not evaluation_data:

        raise ValueError(
            "No eligible customers found."
        )

    return evaluation_data


def get_top_k(
    scores,
    product_ids,
    excluded_indices,
    k,
):

    scores = scores.copy()

    scores[excluded_indices] = -np.inf

    ranked_indices = np.argsort(
        -scores,
        kind="stable",
    )

    valid_indices = ranked_indices[
        np.isfinite(scores[ranked_indices])
    ]

    top_indices = valid_indices[:k]

    return product_ids[top_indices].tolist()


def evaluate_models(model, evaluation_data, k):

    print(f"\nEvaluating models at K={k}...")

    metric_names = [
        "Precision",
        "Recall",
        "HitRate",
        "NDCG",
    ]

    metrics = {
        name: {
            metric: []
            for metric in metric_names
        }
        for name in MODEL_NAMES
    }

    recommended_catalogue = {
        name: set()
        for name in MODEL_NAMES
    }

    total_users = len(evaluation_data)

    start_time = perf_counter()

    for count, (user_id, relevant) in enumerate(
        evaluation_data.items(),
        start=1,
    ):

        components = (
            model.get_score_components(user_id)
        )

        purchased_ids = components[
            "purchased_ids"
        ]

        excluded_indices = [
            model.product_to_index[product_id]
            for product_id in purchased_ids
        ]

        model_scores = {
            "Popularity": components["popularity"],

            "Content-Based": components["content"],

            "Collaborative": components[
                "collaborative"
            ],

            "Hybrid": components["hybrid"],
        }

        for name, scores in model_scores.items():

            recommended = get_top_k(
                scores=scores,
                product_ids=model.product_ids,
                excluded_indices=excluded_indices,
                k=k,
            )

            assert len(recommended) == len(
                set(recommended)
            )

            assert set(recommended).isdisjoint(
                purchased_ids
            )

            metrics[name]["Precision"].append(
                precision_at_k(
                    recommended, relevant, k
                )
            )

            metrics[name]["Recall"].append(
                recall_at_k(
                    recommended, relevant, k
                )
            )

            metrics[name]["HitRate"].append(
                hit_rate_at_k(
                    recommended, relevant, k
                )
            )

            metrics[name]["NDCG"].append(
                ndcg_at_k(
                    recommended, relevant, k
                )
            )

            recommended_catalogue[name].update(
                recommended
            )

        if count % 100 == 0 or count == total_users:

            print(
                f"Evaluated {count:,}/{total_users:,} "
                f"customers"
            )

    elapsed = perf_counter() - start_time

    print(
        f"\nTotal evaluation time: "
        f"{elapsed:.2f} seconds"
    )

    results = []

    for name in MODEL_NAMES:

        coverage = (
            len(recommended_catalogue[name])
            / len(model.product_ids)
        )

        results.append({
            "Model": name,

            f"Precision@{k}": np.mean(
                metrics[name]["Precision"]
            ),

            f"Recall@{k}": np.mean(
                metrics[name]["Recall"]
            ),

            f"HitRate@{k}": np.mean(
                metrics[name]["HitRate"]
            ),

            f"NDCG@{k}": np.mean(
                metrics[name]["NDCG"]
            ),

            f"Coverage@{k}": coverage,

            "UniqueProducts": len(
                recommended_catalogue[name]
            ),

            "EvaluatedUsers": total_users,
        })

    return pd.DataFrame(results)


def calculate_improvements(results, k):

    baseline = results[
        results["Model"] == "Popularity"
    ].iloc[0]

    hybrid = results[
        results["Model"] == "Hybrid"
    ].iloc[0]

    print(
        "\n===== HYBRID VS POPULARITY ====="
    )

    metrics = [
        f"Precision@{k}",
        f"Recall@{k}",
        f"HitRate@{k}",
        f"NDCG@{k}",
        f"Coverage@{k}",
    ]

    for metric in metrics:

        baseline_score = baseline[metric]

        hybrid_score = hybrid[metric]

        if baseline_score > 0:

            improvement = (
                (hybrid_score - baseline_score)
                / baseline_score
            ) * 100

            print(
                f"{metric}: {improvement:+.2f}%"
            )

        else:

            print(
                f"{metric}: undefined "
                "(zero baseline)"
            )


def plot_results(results, k):

    metrics = [
        f"Precision@{k}",
        f"Recall@{k}",
        f"HitRate@{k}",
        f"NDCG@{k}",
        f"Coverage@{k}",
    ]

    colors = [
        "#64748B",
        "#F59E0B",
        "#2563EB",
        "#16A34A",
    ]

    fig, axes = plt.subplots(
        2,
        3,
        figsize=(17, 10),
    )

    axes = axes.flatten()

    for index, metric in enumerate(metrics):

        ax = axes[index]

        values = results[metric] * 100

        bars = ax.bar(
            results["Model"],
            values,
            color=colors,
        )

        ax.set_title(
            metric,
            fontsize=13,
            fontweight="bold",
        )

        ax.set_ylabel("Score (%)")

        ax.tick_params(
            axis="x",
            rotation=20,
        )

        ax.set_ylim(
            0,
            max(values.max() * 1.25, 1),
        )

        ax.grid(
            axis="y",
            alpha=0.25,
        )

        ax.bar_label(
            bars,
            fmt="%.2f",
            padding=3,
        )

    axes[5].axis("off")

    fig.suptitle(
        "ShopSense Recommendation Model Evaluation",
        fontsize=18,
        fontweight="bold",
    )

    plt.tight_layout()

    plt.savefig(
        REPORTS_DIR / "model_comparison.png",
        dpi=200,
        bbox_inches="tight",
    )

    plt.close()


def main():

    test_metrics()

    print("\nLoading test dataset...")

    test_df = pd.read_csv(
        TEST_PATH,
        dtype={
            "StockCode": str,
            "CustomerID": int,
        },
        parse_dates=["InvoiceDate"],
    )

    model = HybridRecommender().load_models()

    evaluation_data = prepare_evaluation_data(
        model,
        test_df,
    )

    results = evaluate_models(
        model,
        evaluation_data,
        K,
    )

    print("\n===== MODEL COMPARISON =====\n")

    print(
        results.round(6).to_string(index=False)
    )

    calculate_improvements(results, K)

    results.to_csv(
        REPORTS_DIR / "evaluation_results.csv",
        index=False,
    )

    plot_results(results, K)

    print("\nEvaluation completed successfully.")

    print(f"Reports saved to: {REPORTS_DIR}")


if __name__ == "__main__":

    main()