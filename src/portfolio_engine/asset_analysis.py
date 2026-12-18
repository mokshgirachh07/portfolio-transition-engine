
from pathlib import Path
import pandas as pd

from portfolio_engine.metrics import (
    calculate_annualized_return,
    calculate_annualized_volatility,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_PATH = PROJECT_ROOT / "data" / "processed" / "aligned_returns.csv"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "asset_metrics.csv"


def analyze_assets():
    returns = pd.read_csv(
        INPUT_PATH,
        index_col="Date",
        parse_dates=True
    )

    results = []

    for asset in returns.columns:
        asset_returns = returns[asset].dropna()

        annualized_return = calculate_annualized_return(asset_returns)
        annualized_volatility = calculate_annualized_volatility(asset_returns)

        results.append({
            "Asset": asset,
            "Annualized Return": annualized_return,
            "Annualized Volatility": annualized_volatility,
        })

    metrics = pd.DataFrame(results)
    metrics = metrics.set_index("Asset")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    metrics.to_csv(OUTPUT_PATH)

    print("Asset analysis completed!")

    print("\nAnnualized asset metrics:")
    print(metrics)

    print(f"\nSaved results to: {OUTPUT_PATH}")

    return metrics


if __name__ == "__main__":
    analyze_assets()
