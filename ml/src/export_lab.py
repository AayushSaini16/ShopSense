from pathlib import Path

import json

import numpy as np
import pandas as pd

from scipy.sparse import save_npz

from hybrid import HybridRecommender


ML_DIR = Path(__file__).resolve().parent.parent

PROJECT_DIR = ML_DIR.parent

EXPORT_DIR = (
    PROJECT_DIR
    / "backend"
    / "app"
    / "ml_artifacts"
)

EXPORT_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


def export_models():

    print("Loading trained ML models...")

    model = HybridRecommender().load_models()

    collaborative = model.collaborative

    content = model.content

    product_ids = model.product_ids

    user_ids = collaborative.user_ids

    print("\n===== MODEL INFORMATION =====")

    print(f"Customers: {len(user_ids):,}")

    print(f"Products: {len(product_ids):,}")

    print(
        f"User embeddings: "
        f"{collaborative.user_embeddings.shape}"
    )

    print(
        f"Product embeddings: "
        f"{collaborative.product_embeddings.shape}"
    )

    # Export learned numerical representations

    np.savez_compressed(
        EXPORT_DIR / "embeddings.npz",

        user_embeddings=(
            collaborative.user_embeddings
            .astype(np.float32)
        ),

        product_embeddings=(
            collaborative.product_embeddings
            .astype(np.float32)
        ),

        popularity_scores=(
            model.popularity_scores
            .astype(np.float32)
        ),

        product_ids=np.asarray(
            product_ids,
            dtype=str,
        ),
    )

    print("\nEmbeddings exported successfully.")

    # Align TF-IDF rows with collaborative
    # product ordering

    aligned_tfidf = (
        content.tfidf_matrix[
            model.content_indices
        ]
        .tocsr()
        .astype(np.float32)
    )

    save_npz(
        EXPORT_DIR / "tfidf_matrix.npz",
        aligned_tfidf,
        compressed=True,
    )

    print("TF-IDF matrix exported successfully.")

    # Export sparse customer interaction matrix

    interaction_matrix = (
        collaborative.interaction_matrix
        .tocsr()
        .astype(np.float32)
    )

    save_npz(
        EXPORT_DIR / "interactions.npz",
        interaction_matrix,
        compressed=True,
    )

    print("Interaction matrix exported successfully.")

    # Product metadata

    product_metadata = {
        str(product_id): str(
            model.product_descriptions[
                product_id
            ]
        )
        for product_id in product_ids
    }

    with open(
        EXPORT_DIR / "products.json",
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            product_metadata,
            file,
            ensure_ascii=False,
            separators=(",", ":"),
        )

    print("Product descriptions exported.")

    # Create anonymous demo customer profiles

    history_sizes = np.diff(
        interaction_matrix.indptr
    )

    demo_profiles = []

    # Include customers used during development

    selected_customers = [
        16650,
        12577,
        14779,
        12346,
        12350,
    ]

    selected_indices = [
        collaborative.user_to_index[customer_id]
        for customer_id in selected_customers
        if customer_id
        in collaborative.user_to_index
    ]

    # Include additional historical profiles

    rng = np.random.default_rng(42)

    eligible_indices = [
        index
        for index, count in enumerate(history_sizes)
        if 5 <= count <= 200
        and index not in selected_indices
    ]

    extra_indices = rng.choice(
        eligible_indices,
        size=min(25, len(eligible_indices)),
        replace=False,
    )

    selected_indices.extend(
        int(index)
        for index in extra_indices
    )

    for number, index in enumerate(
        selected_indices,
        start=1,
    ):

        demo_profiles.append({
            "profile_id": number,
            "row_index": int(index),
            "history_size": int(
                history_sizes[index]
            ),
        })

    with open(
        EXPORT_DIR / "profiles.json",
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            demo_profiles,
            file,
            indent=2,
        )

    print(
        f"Demo profiles exported: "
        f"{len(demo_profiles)}"
    )

    # Export dataset statistics

    total_possible = (
        len(user_ids) * len(product_ids)
    )

    sparsity = (
        1 - interaction_matrix.nnz
        / total_possible
    ) * 100

    statistics = {
        "customers": int(len(user_ids)),

        "products": int(len(product_ids)),

        "interactions": int(
            interaction_matrix.nnz
        ),

        "sparsity": round(
            float(sparsity),
            2,
        ),

        "latent_factors": int(
            collaborative.n_components
        ),

        "vocabulary_size": int(
            aligned_tfidf.shape[1]
        ),

        "explained_variance": round(
            float(
                collaborative.svd
                .explained_variance_ratio_
                .sum()
            ) * 100,
            2,
        ),
    }

    with open(
        EXPORT_DIR / "statistics.json",
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            statistics,
            file,
            indent=2,
        )

    print("Dataset statistics exported.")

    # Export actual evaluation results

    evaluation_path = (
        ML_DIR
        / "reports"
        / "evaluation_results.csv"
    )

    if not evaluation_path.exists():

        raise FileNotFoundError(
            "Run evaluate.py before exporting."
        )

    evaluation = pd.read_csv(
        evaluation_path
    )

    evaluation.to_json(
        EXPORT_DIR / "evaluation.json",
        orient="records",
        indent=2,
    )

    print("Evaluation metrics exported.")

    # Verify dimensions

    assert (
        aligned_tfidf.shape[0]
        == len(product_ids)
    )

    assert (
        interaction_matrix.shape
        == (len(user_ids), len(product_ids))
    )

    assert (
        collaborative.product_embeddings.shape[0]
        == len(product_ids)
    )

    assert (
        collaborative.user_embeddings.shape[0]
        == len(user_ids)
    )

    assert len(product_metadata) == len(
        product_ids
    )

    print("\nAll dimension checks passed.")

    # Calculate artifact sizes

    print("\n===== EXPORTED FILES =====")

    total_size = 0

    for file in sorted(EXPORT_DIR.iterdir()):

        if file.is_file():

            size_mb = (
                file.stat().st_size
                / (1024 * 1024)
            )

            total_size += size_mb

            print(
                f"{file.name}: "
                f"{size_mb:.3f} MB"
            )

    print(
        f"\nTotal exported size: "
        f"{total_size:.3f} MB"
    )

    print(f"\nExport directory: {EXPORT_DIR}")

    print(
        "\nML artifact export completed successfully."
    )


if __name__ == "__main__":

    export_models()