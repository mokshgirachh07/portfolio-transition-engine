
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[3]

RAW_DATA_PATH = PROJECT_ROOT / "data/raw/prices.csv"
PROCESSED_DIR = PROJECT_ROOT / "data/processed"


def load_prices() -> pd.DataFrame:
    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError(
            f"Price dataset not found: {RAW_DATA_PATH}"
        )

    prices = pd.read_csv(
        RAW_DATA_PATH,
        index_col="Date",
        parse_dates=True
    )

    prices = prices.sort_index()

    if prices.empty:
        raise ValueError("Price dataset is empty")

    return prices


def validate_prices(prices: pd.DataFrame) -> pd.DataFrame:
    if prices.empty:
        raise ValueError("Price dataset is empty")

    if prices.index.has_duplicates:
        raise ValueError("Duplicate dates detected")

    if not prices.index.is_monotonic_increasing:
        raise ValueError("Dates must be sorted")

    if prices.isna().all().any():
        raise ValueError("An asset contains no valid prices")

    if (prices.dropna() <= 0).any().any():
        raise ValueError("Non-positive prices detected")

    return prices


def calculate_returns(prices):
    simple_returns = pd.DataFrame(index=prices.index)
    log_returns = pd.DataFrame(index=prices.index)

    for column in prices.columns:
        # Remove dates where this asset has no price
        asset_prices = prices[column].dropna()

        # Calculate returns using consecutive available prices
        simple_returns[column] = asset_prices.pct_change(fill_method=None)
        log_returns[column] = np.log(asset_prices).diff()

    return simple_returns, log_returns


def process_data():

    prices = load_prices()

    prices = validate_prices(prices)

    simple_returns, log_returns = calculate_returns(prices)

    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    simple_returns.to_csv(
        PROCESSED_DIR / "simple_returns.csv",
        index_label="Date"
    )

    log_returns.to_csv(
        PROCESSED_DIR / "log_returns.csv",
        index_label="Date"
    )

    print("Data processing completed!")

    print("\nSimple returns preview:")
    print(simple_returns.head())

    print("\nLog returns preview:")
    print(log_returns.head())

    print("\nMissing values:")
    print(simple_returns.isna().sum())

    return simple_returns, log_returns


if __name__ == "__main__":
    process_data()
