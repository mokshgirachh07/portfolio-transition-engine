
from pathlib import Path

import pandas as pd

from portfolio_engine.transition import (
    CURRENT_WEIGHTS,
    PROPOSED_WEIGHTS,
    TRANSITION_LEVELS,
    calculate_transition_weights,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_PATH = (
    PROJECT_ROOT / "data" / "processed" / "cost_analysis.csv"
)

# Illustrative investor portfolio value: ₹10 lakh
PORTFOLIO_VALUE = 1_000_000

# Illustrative transaction cost: 0.5% per rupee traded
TRANSACTION_COST_RATE = 0.005


def calculate_transaction_cost(
    current_weights,
    new_weights,
    portfolio_value,
    transaction_cost_rate,
):
    """
    Calculate one-time transaction costs for moving from
    current portfolio weights to new portfolio weights.

    Assumes that only the net allocation changes are traded.
    """

    if portfolio_value <= 0:
        raise ValueError("Portfolio value must be positive.")

    if not 0 <= transaction_cost_rate <= 1:
        raise ValueError(
            "Transaction cost rate must be between 0 and 1."
        )

    if set(current_weights) != set(new_weights):
        raise ValueError(
            "Current and new portfolios must contain the same assets."
        )

    if not abs(sum(current_weights.values()) - 1.0) < 1e-9:
        raise ValueError("Current weights must sum to 1.")

    if not abs(sum(new_weights.values()) - 1.0) < 1e-9:
        raise ValueError("New weights must sum to 1.")

    sell_amount = 0.0
    buy_amount = 0.0

    for asset in current_weights:

        weight_change = (
            new_weights[asset] - current_weights[asset]
        )

        if weight_change < 0:
            sell_amount += abs(weight_change) * portfolio_value

        elif weight_change > 0:
            buy_amount += weight_change * portfolio_value

    total_traded_amount = sell_amount + buy_amount

    transaction_cost = (
        total_traded_amount * transaction_cost_rate
    )

    return {
        "Sell Amount": sell_amount,
        "Buy Amount": buy_amount,
        "Total Traded Amount": total_traded_amount,
        "Transaction Cost": transaction_cost,
        "Portfolio Value After Cost": (
            portfolio_value - transaction_cost
        ),
    }


def analyze_transaction_costs():

    results = []

    for percentage in TRANSITION_LEVELS:

        new_weights = calculate_transition_weights(
            CURRENT_WEIGHTS,
            PROPOSED_WEIGHTS,
            percentage,
        )

        cost_results = calculate_transaction_cost(
            current_weights=CURRENT_WEIGHTS,
            new_weights=new_weights,
            portfolio_value=PORTFOLIO_VALUE,
            transaction_cost_rate=TRANSACTION_COST_RATE,
        )

        results.append({
            "Transition Percentage": percentage,
            **cost_results,
        })

    results_df = pd.DataFrame(results)

    results_df.to_csv(OUTPUT_PATH, index=False)

    print("Transaction cost analysis completed!")

    print("\nAssumptions:")
    print(f"Portfolio value: ₹{PORTFOLIO_VALUE:,.2f}")
    print(
        f"Transaction cost rate: "
        f"{TRANSACTION_COST_RATE * 100:.2f}%"
    )

    print("\nTransaction cost results:")

    print(
        results_df.to_string(
            index=False,
            formatters={
                column: lambda value: f"₹{value:,.2f}"
                for column in [
                    "Sell Amount",
                    "Buy Amount",
                    "Total Traded Amount",
                    "Transaction Cost",
                    "Portfolio Value After Cost",
                ]
            },
        )
    )

    print(f"\nSaved results to: {OUTPUT_PATH}")

    return results_df


if __name__ == "__main__":
    analyze_transaction_costs()
