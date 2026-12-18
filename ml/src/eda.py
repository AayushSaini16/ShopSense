from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "train.csv"

REPORTS_DIR = BASE_DIR / "reports"

REPORTS_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")


def load_data():

    return pd.read_csv(
        DATA_PATH,
        dtype={"StockCode": str},
        parse_dates=["InvoiceDate"],
    )


def dataset_statistics(df):

    total_users = df["CustomerID"].nunique()

    total_products = df["StockCode"].nunique()

    unique_interactions = df[
        ["CustomerID", "StockCode"]
    ].drop_duplicates().shape[0]

    possible_interactions = total_users * total_products

    sparsity = (
        1 - unique_interactions / possible_interactions
    ) * 100

    print("\n===== INTERACTION STATISTICS =====")

    print(f"Total users: {total_users:,}")

    print(f"Total products: {total_products:,}")

    print(f"Unique interactions: {unique_interactions:,}")

    print(f"Possible interactions: {possible_interactions:,}")

    print(f"Matrix sparsity: {sparsity:.2f}%")

    print(
        f"Average unique products per user: "
        f"{unique_interactions / total_users:.2f}"
    )

    print(
        f"Average users per product: "
        f"{unique_interactions / total_products:.2f}"
    )


def popular_products(df):

    popularity = (
        df.groupby("StockCode")["CustomerID"]
        .nunique()
        .sort_values(ascending=False)
    )

    descriptions = (
        df.groupby("StockCode")["Description"]
        .last()
    )

    top_products = pd.DataFrame({
        "Description": descriptions,
        "Customers": popularity,
    }).sort_values(
        "Customers",
        ascending=False,
    ).head(10)

    print("\n===== TOP 10 PRODUCTS =====")

    print(top_products.to_string())

    plt.figure(figsize=(12, 7))

    sns.barplot(
        data=top_products,
        x="Customers",
        y="Description",
        color="royalblue",
    )

    plt.title("Top 10 Products by Unique Customers")

    plt.xlabel("Number of Unique Customers")

    plt.ylabel("Product")

    plt.tight_layout()

    plt.savefig(
        REPORTS_DIR / "top_products.png",
        dpi=200,
    )

    plt.close()


def customer_distribution(df):

    customer_activity = (
        df.groupby("CustomerID")["StockCode"]
        .nunique()
    )

    print("\n===== CUSTOMER ACTIVITY =====")

    print(customer_activity.describe())

    plt.figure(figsize=(10, 6))

    sns.histplot(
        customer_activity,
        bins=60,
        color="purple",
    )

    plt.title("Customer Purchase Distribution")

    plt.xlabel("Unique Products Purchased")

    plt.ylabel("Number of Customers")

    plt.tight_layout()

    plt.savefig(
        REPORTS_DIR / "customer_distribution.png",
        dpi=200,
    )

    plt.close()


def product_distribution(df):

    product_activity = (
        df.groupby("StockCode")["CustomerID"]
        .nunique()
        .sort_values(ascending=False)
    )

    print("\n===== PRODUCT POPULARITY =====")

    print(product_activity.describe())

    plt.figure(figsize=(10, 6))

    plt.plot(
        range(1, len(product_activity) + 1),
        product_activity.values,
        color="darkorange",
        linewidth=2,
    )

    plt.title("Product Popularity Distribution")

    plt.xlabel("Product Rank")

    plt.ylabel("Unique Customers")

    plt.tight_layout()

    plt.savefig(
        REPORTS_DIR / "product_distribution.png",
        dpi=200,
    )

    plt.close()


def monthly_transactions(df):

    monthly = (
        df.groupby(
            df["InvoiceDate"].dt.to_period("M")
        )["InvoiceNo"]
        .nunique()
    )

    print("\n===== MONTHLY INVOICES =====")

    print(monthly)

    plt.figure(figsize=(12, 6))

    plt.plot(
        monthly.index.astype(str),
        monthly.values,
        marker="o",
        color="green",
        linewidth=2,
    )

    plt.title("Monthly Transaction Trends")

    plt.xlabel("Month")

    plt.ylabel("Unique Invoices")

    plt.xticks(rotation=45)

    plt.tight_layout()

    plt.savefig(
        REPORTS_DIR / "monthly_transactions.png",
        dpi=200,
    )

    plt.close()


def main():

    df = load_data()

    dataset_statistics(df)

    popular_products(df)

    customer_distribution(df)

    product_distribution(df)

    monthly_transactions(df)

    print("\nEDA completed successfully.")

    print(f"Reports saved in: {REPORTS_DIR}")


if __name__ == "__main__":
    main()