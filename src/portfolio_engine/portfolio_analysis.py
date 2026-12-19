
from pathlib import Path
import pandas as pd

from portfolio_engine.portfolio import calculate_portfolio_returns
from portfolio_engine.metrics import (
    calculate_annualized_return,
    calculate_annualized_volatility,
    calculate_sharpe_ratio,
    calculate_max_drawdown,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_PATH = PROJECT_ROOT / "data" / "processed" / "aligned_returns.csv"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "portfolio_analysis.csv"

# Example portfolio allocation
PORTFOLIO_WEIGHTS = {
    "Bitcoin": 0.20,
    "Gold": 0.30,
    "Copper": 0.10,
    "Equity": 0.40,
}

RISK_FREE_RATE = 0.0


def analyze_portfolio():
    # Load aligned asset returns
    asset_returns = pd.read_csv(
        INPUT_PATH,
        index_col="Date",
        parse_dates=True
    )

    # Calculate daily portfolio returns
    portfolio_returns = calculate_portfolio_returns(
        asset_returns,
        PORTFOLIO_WEIGHTS
    )

    # Calculate portfolio metrics
    annualized_return = calculate_annualized_return(portfolio_returns)

    annualized_volatility = calculate_annualized_volatility(
        portfolio_returns
    )

    sharpe_ratio = calculate_sharpe_ratio(
        portfolio_returns,
        risk_free_rate=RISK_FREE_RATE
    )

    max_drawdown = calculate_max_drawdown(portfolio_returns)

    # Store results
    results = pd.DataFrame({
        "Metric": [
            "Annualized Return",
            "Annualized Volatility",
            "Sharpe Ratio",
            "Maximum Drawdown",
        ],
        "Value": [
            annualized_return,
            annualized_volatility,
            sharpe_ratio,
            max_drawdown,
        ],
    }).set_index("Metric")

    # Save portfolio returns and metrics
    portfolio_returns.to_csv(
        PROJECT_ROOT / "data" / "processed" / "portfolio_returns.csv",
        header=["Portfolio Return"],
        index_label="Date"
    )

    results.to_csv(OUTPUT_PATH)

    print("Portfolio analysis completed!")

    print("\nPortfolio weights:")
    for asset, weight in PORTFOLIO_WEIGHTS.items():
        print(f"{asset}: {weight:.0%}")

    print("\nPortfolio metrics:")
    print(results)

    print(f"\nSaved metrics to: {OUTPUT_PATH}")

    return portfolio_returns, results


if __name__ == "__main__":
    analyze_portfolio()
