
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

INPUT_PATH = (
    PROJECT_ROOT / "data" / "processed" / "aligned_returns.csv"
)

OUTPUT_PATH = (
    PROJECT_ROOT / "data" / "processed" / "transition_analysis.csv"
)

WEIGHTS_OUTPUT_PATH = (
    PROJECT_ROOT / "data" / "processed" / "transition_weights.csv"
)


# Current Investment (CI)
CURRENT_WEIGHTS = {
    "Bitcoin": 0.20,
    "Gold": 0.30,
    "Copper": 0.10,
    "Equity": 0.40,
}


# Proposed Investment (PI)
PROPOSED_WEIGHTS = {
    "Bitcoin": 0.05,
    "Gold": 0.25,
    "Copper": 0.10,
    "Equity": 0.60,
}


# Transition percentages
TRANSITION_LEVELS = [0, 25, 50, 75, 100]

RISK_FREE_RATE = 0.0


def calculate_transition_weights(
    current_weights,
    proposed_weights,
    transition_percentage,
):
    """
    Calculate the new portfolio allocation after transitioning
    a percentage of the current portfolio into the proposed portfolio.
    """

    if set(current_weights) != set(proposed_weights):
        raise ValueError(
            "Current and proposed portfolios must contain the same assets."
        )

    if not 0 <= transition_percentage <= 100:
        raise ValueError(
            "Transition percentage must be between 0 and 100."
        )

    if not all(
        pd.notna(weight) and weight >= 0
        for weight in current_weights.values()
    ):
        raise ValueError("Current portfolio weights must be non-negative.")

    if not all(
        pd.notna(weight) and weight >= 0
        for weight in proposed_weights.values()
    ):
        raise ValueError("Proposed portfolio weights must be non-negative.")

    if not abs(sum(current_weights.values()) - 1.0) < 1e-9:
        raise ValueError("Current portfolio weights must sum to 1.")

    if not abs(sum(proposed_weights.values()) - 1.0) < 1e-9:
        raise ValueError("Proposed portfolio weights must sum to 1.")

    alpha = transition_percentage / 100

    new_weights = {}

    for asset in current_weights:
        new_weights[asset] = (
            (1 - alpha) * current_weights[asset]
            + alpha * proposed_weights[asset]
        )

    return new_weights


def analyze_transitions():

    asset_returns = pd.read_csv(
        INPUT_PATH,
        index_col="Date",
        parse_dates=True,
    )

    transition_results = []
    transition_weights = []

    for percentage in TRANSITION_LEVELS:

        weights = calculate_transition_weights(
            CURRENT_WEIGHTS,
            PROPOSED_WEIGHTS,
            percentage,
        )

        portfolio_returns = calculate_portfolio_returns(
            asset_returns,
            weights,
        )

        annualized_return = calculate_annualized_return(
            portfolio_returns
        )

        annualized_volatility = calculate_annualized_volatility(
            portfolio_returns
        )

        sharpe_ratio = calculate_sharpe_ratio(
            portfolio_returns,
            risk_free_rate=RISK_FREE_RATE,
        )

        max_drawdown = calculate_max_drawdown(
            portfolio_returns
        )

        transition_results.append({
            "Transition Percentage": percentage,
            "Annualized Return": annualized_return,
            "Annualized Volatility": annualized_volatility,
            "Sharpe Ratio": sharpe_ratio,
            "Maximum Drawdown": max_drawdown,
        })

        weights_row = {
            "Transition Percentage": percentage,
            **weights,
        }

        transition_weights.append(weights_row)

    results_df = pd.DataFrame(transition_results)
    weights_df = pd.DataFrame(transition_weights)

    results_df.to_csv(OUTPUT_PATH, index=False)
    weights_df.to_csv(WEIGHTS_OUTPUT_PATH, index=False)

    print("Portfolio transition analysis completed!")

    print("\nTransition performance:")
    print(results_df.to_string(index=False))

    print("\nTransition allocations:")
    print(weights_df.to_string(index=False))

    print(f"\nSaved analysis to: {OUTPUT_PATH}")
    print(f"Saved allocations to: {WEIGHTS_OUTPUT_PATH}")

    return results_df, weights_df


if __name__ == "__main__":
    analyze_transitions()
