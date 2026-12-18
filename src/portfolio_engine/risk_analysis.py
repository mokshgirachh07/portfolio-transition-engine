
from pathlib import Path
import pandas as pd

from portfolio_engine.metrics import (
    calculate_sharpe_ratio,
    calculate_max_drawdown,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_PATH = PROJECT_ROOT / "data" / "processed" / "aligned_returns.csv"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "risk_metrics.csv"

# Initial assumption for exploration.
# We will replace this with an appropriate market-based rate later.
RISK_FREE_RATE = 0.0


def analyze_risk():
    returns = pd.read_csv(
        INPUT_PATH,
        index_col="Date",
        parse_dates=True
    )

    results = []

    for asset in returns.columns:
        asset_returns = returns[asset].dropna()

        sharpe = calculate_sharpe_ratio(
            asset_returns,
            risk_free_rate=RISK_FREE_RATE
        )

        max_drawdown = calculate_max_drawdown(asset_returns)

        results.append({
            "Asset": asset,
            "Sharpe Ratio": sharpe,
            "Maximum Drawdown": max_drawdown,
        })

    metrics = pd.DataFrame(results).set_index("Asset")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    metrics.to_csv(OUTPUT_PATH)

    print("Risk analysis completed!")
    print("\nRisk metrics:")
    print(metrics)

    print(f"\nSaved results to: {OUTPUT_PATH}")

    return metrics


if __name__ == "__main__":
    analyze_risk()
