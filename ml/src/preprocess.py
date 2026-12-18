from pathlib import Path

import pandas as pd


# Project paths

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DATA_PATH = (
    BASE_DIR / "data" / "raw" / "Online Retail.xlsx"
)

PROCESSED_DIR = BASE_DIR / "data" / "processed"


def load_data() -> pd.DataFrame:

    print("Loading dataset...")

    df = pd.read_excel(
        RAW_DATA_PATH,
        engine="openpyxl",
        dtype={
            "InvoiceNo": str,
            "StockCode": str,
        },
    )

    print(f"Original dataset shape: {df.shape}")

    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:

    df = df.copy()

    # Remove rows with missing essential information

    df = df.dropna(
        subset=[
            "CustomerID",
            "StockCode",
            "Description",
            "InvoiceNo",
            "InvoiceDate",
        ]
    ).copy()

    # Remove cancelled transactions

    df = df[
        ~df["InvoiceNo"].str.upper().str.startswith("C")
    ].copy()

    # Keep positive purchases

    df = df[
        (df["Quantity"] > 0)
        & (df["UnitPrice"] > 0)
    ].copy()

    # Standardize identifiers

    df["CustomerID"] = (
        df["CustomerID"].astype("int64")
    )

    df["StockCode"] = (
        df["StockCode"]
        .str.strip()
        .str.upper()
    )

    # Remove non-product codes such as postage and fees

    df = df[
        df["StockCode"].str.fullmatch(r"\d{5}[A-Z]*")
    ].copy()

    # Normalize product descriptions

    df["Description"] = (
        df["Description"]
        .str.lower()
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )

    df = df[df["Description"] != ""].copy()

    # Convert timestamps

    df["InvoiceDate"] = pd.to_datetime(
        df["InvoiceDate"]
    )

    # Remove exact duplicate rows

    df = df.drop_duplicates().copy()

    # Calculate transaction line value

    df["TotalPrice"] = (
        df["Quantity"] * df["UnitPrice"]
    ).round(2)

    # Sort chronologically

    df = df.sort_values(
        "InvoiceDate",
        kind="stable",
    ).reset_index(drop=True)

    return df


def create_train_test_split(
    df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:

    cutoff_date = pd.Timestamp("2011-11-01")

    train_df = df[
        df["InvoiceDate"] < cutoff_date
    ].copy()

    test_df = df[
        df["InvoiceDate"] >= cutoff_date
    ].copy()

    if train_df.empty or test_df.empty:
        raise ValueError("Invalid train-test split")

    assert (
        train_df["InvoiceDate"].max()
        < test_df["InvoiceDate"].min()
    )

    return train_df, test_df


def display_statistics(df: pd.DataFrame) -> None:

    print("\n===== DATASET STATISTICS =====")

    print(f"Total rows: {len(df):,}")

    print(
        f"Unique customers: "
        f"{df['CustomerID'].nunique():,}"
    )

    print(
        f"Unique products: "
        f"{df['StockCode'].nunique():,}"
    )

    print(
        f"Unique invoices: "
        f"{df['InvoiceNo'].nunique():,}"
    )

    print(
        f"Missing values: "
        f"{df.isna().sum().sum():,}"
    )

    print(
        f"Duplicate rows: "
        f"{df.duplicated().sum():,}"
    )

    print(
        f"Start date: {df['InvoiceDate'].min()}"
    )

    print(
        f"End date: {df['InvoiceDate'].max()}"
    )


def save_data(
    df: pd.DataFrame,
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
) -> None:

    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    df.to_csv(
        PROCESSED_DIR / "transactions.csv",
        index=False,
    )

    train_df.to_csv(
        PROCESSED_DIR / "train.csv",
        index=False,
    )

    test_df.to_csv(
        PROCESSED_DIR / "test.csv",
        index=False,
    )

    print("\nProcessed datasets saved successfully.")


def main():

    df = load_data()

    print("\nMissing values before cleaning:")

    print(df.isna().sum())

    df = clean_data(df)

    display_statistics(df)

    train_df, test_df = create_train_test_split(df)

    print("\n===== TRAIN TEST SPLIT =====")

    print(f"Training rows: {len(train_df):,}")

    print(f"Testing rows: {len(test_df):,}")

    save_data(df, train_df, test_df)


if __name__ == "__main__":
    main()