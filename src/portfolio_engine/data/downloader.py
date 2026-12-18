
from pathlib import Path

import pandas as pd
import yfinance as yf


# Project root: portfolio-transition-engine/
PROJECT_ROOT = Path(__file__).resolve().parents[3]

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

START_DATE = "2020-01-01"

ASSETS = {
    "Bitcoin": "BTC-USD",
    "Gold": "GLD",
    "Copper": "CPER",
    "Equity": "SPY",
}


def download_asset_prices(
    asset_name: str,
    ticker: str,
    start_date: str
) -> pd.Series:

    print(f"Downloading {asset_name} ({ticker})...")

    history = yf.Ticker(ticker).history(
        start=start_date,
        interval="1d",
        auto_adjust=True,
        actions=False
    )

    if history.empty:
        raise ValueError(
            f"No historical data received for {ticker}"
        )

    if "Close" not in history.columns:
        raise ValueError(
            f"Closing prices unavailable for {ticker}"
        )

    prices = history["Close"].copy()

    # Remove timezone information and normalize dates.
    prices.index = (
        pd.to_datetime(prices.index)
        .tz_localize(None)
        .normalize()
    )

    prices = prices[~prices.index.duplicated(keep="last")]
    prices = prices.sort_index()

    if (prices.dropna() <= 0).any():
        raise ValueError(
            f"Invalid non-positive prices found for {ticker}"
        )

    prices.name = asset_name

    print(
        f"Downloaded {len(prices)} observations "
        f"for {asset_name}"
    )

    return prices


def download_all_assets() -> pd.DataFrame:

    all_prices = []

    for asset_name, ticker in ASSETS.items():

        try:
            prices = download_asset_prices(
                asset_name,
                ticker,
                START_DATE
            )

            all_prices.append(prices)

        except Exception as error:
            print(
                f"ERROR downloading {asset_name}: {error}"
            )

    if not all_prices:
        raise RuntimeError(
            "No asset data could be downloaded."
        )

    # Outer join preserves dates available for any asset.
    combined_prices = pd.concat(
        all_prices,
        axis=1,
        join="outer"
    )

    combined_prices = combined_prices.sort_index()

    combined_prices = combined_prices.dropna(how="all")

    RAW_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = RAW_DATA_DIR / "prices.csv"

    combined_prices.to_csv(
        output_path,
        index_label="Date"
    )

    print("\nData download completed!")
    print(f"Saved to: {output_path}")
    print("\nDataset preview:")
    print(combined_prices.head())

    print("\nDataset information:")
    print(combined_prices.info())

    return combined_prices


if __name__ == "__main__":
    download_all_assets()
