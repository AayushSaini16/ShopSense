import sys

from pathlib import Path

import numpy as np

from hybrid import HybridRecommender


PROJECT_DIR = (
    Path(__file__).resolve().parents[2]
)

BACKEND_DIR = PROJECT_DIR / "backend"

sys.path.insert(
    0,
    str(BACKEND_DIR)
)


from app.services.lab_engine import (
    RecommendationLabEngine,
)


def main():

    print("Loading original trained models...")

    original = HybridRecommender().load_models()

    print("\nLoading exported inference engine...")

    deployed = RecommendationLabEngine()

    print("\nVerifying predictions...\n")

    algorithms = [
        "popularity",
        "content",
        "collaborative",
        "hybrid",
    ]

    checks = 0

    for profile in deployed.profiles:

        profile_id = profile["profile_id"]

        row_index = profile["row_index"]

        original_user_id = int(
            original.collaborative.user_ids[
                row_index
            ]
        )

        original_scores = (
            original.get_score_components(
                original_user_id
            )
        )

        deployed_scores = (
            deployed.calculate_scores(
                profile_id
            )
        )

        for algorithm in algorithms:

            np.testing.assert_allclose(
                original_scores[algorithm],
                deployed_scores[algorithm],
                rtol=1e-5,
                atol=1e-6,
            )

            checks += 1

        original_results = original.recommend(
            user_id=original_user_id,
            k=10,
        )

        deployed_results = deployed.recommend(
            profile_id=profile_id,
            algorithm="hybrid",
            k=10,
        )

        original_ids = (
            original_results["StockCode"]
            .astype(str)
            .tolist()
        )

        deployed_ids = [
            item["product_id"]
            for item in deployed_results["items"]
        ]

        assert original_ids == deployed_ids, (
            f"Ranking mismatch for "
            f"profile {profile_id}"
        )

        print(
            f"Profile {profile_id:02d}: PASSED"
        )

    print("\n===== VERIFICATION SUMMARY =====")

    print(
        f"Profiles verified: "
        f"{len(deployed.profiles)}"
    )

    print(
        f"Algorithm score comparisons: "
        f"{checks}"
    )

    print(
        f"Hybrid ranking comparisons: "
        f"{len(deployed.profiles)}"
    )

    print(
        "\nAll model verification checks passed."
    )


if __name__ == "__main__":

    main()