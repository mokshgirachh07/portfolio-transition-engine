
from pathlib import Path

import numpy as np
import pandas as pd

from portfolio_engine.portfolio import calculate_portfolio_returns
from portfolio_engine.metrics import (
    calculate_annualized_return,
    calculate_annualized_volatility,
    calculate_sharpe_ratio,
    calculate_max_drawdown,
)

from portfolio_engine.transition import (
    CURRENT_WEIGHTS,
    PROPOSED_WEIGHTS,
    TRANSITION_LEVELS,
    calculate_transition_weights,
)

from portfolio_engine.cost_analysis import (
    PORTFOLIO_VALUE,
    TRANSACTION_COST_RATE,
    calculate_transaction_cost,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_PATH = (
    PROJECT_ROOT / "data" / "processed" / "aligned_returns.csv"
)

OUTPUT_PATH = (
    PROJECT_ROOT / "data" / "processed" / "net_performance_analysis.csv"
)

RISK_FREE_RATE = 0.0
TRADING_DAYS_PER_YEAR = 252


def calculate_net_wealth(
    portfolio_returns,
    initial_value,
    transaction_cost,
):
    """
    Calculate portfolio wealth after deducting the one-time
    transaction cost at the beginning of the investment period.
    """

    if initial_value <= 0:
        raise ValueError("Initial portfolio value must be positive.")

    if transaction_cost < 0 or transaction_cost >= initial_value:
        raise ValueError("Transaction cost must be non-negative and less than initial value.")

    if portfolio_returns.empty:
        raise ValueError("Portfolio returns cannot be empty.")

    if portfolio_returns.isna().any():
        raise ValueError("Portfolio returns contain missing values.")

    if (portfolio_returns <= -1).any():
        raise ValueError("Portfolio returns cannot be less than or equal to -100%.")

    # Wealth before paying the transition cost
    initial_wealth = initial_value

    # Deduct the one-time transition cost
    invested_wealth = initial_value - transaction_cost

    # Apply daily portfolio returns to the remaining wealth
    net_wealth = invested_wealth * (1 + portfolio_returns).cumprod()

    # Include the original starting value to capture the initial fee
    net_wealth = pd.concat([
        pd.Series([initial_wealth], index=["Initial"]),
        net_wealth,
    ])

    return net_wealth


def calculate_net_annualized_return(
    net_wealth,
    initial_value,
    observations,
):
    """
    Calculate annualized return using original starting capital
    and ending wealth after transaction costs.
    """

    if observations <= 0:
        raise ValueError("Observations must be positive.")

    ending_value = net_wealth.iloc[-1]

    if ending_value <= 0:
        raise ValueError("Ending portfolio value must be positive.")

    total_growth = ending_value / initial_value

    return (
        total_growth ** (TRADING_DAYS_PER_YEAR / observations)
    ) - 1


def calculate_drawdown_from_wealth(wealth):
    """
    Calculate maximum drawdown from a portfolio wealth series.
    """

    running_peak = wealth.cummax()

    drawdowns = wealth / running_peak - 1

    return drawdowns.min()


def analyze_net_performance():

    asset_returns = pd.read_csv(
        INPUT_PATH,
        index_col="Date",
        parse_dates=True,
    )

    results = []

    for percentage in TRANSITION_LEVELS:

        # Calculate the portfolio allocation
        weights = calculate_transition_weights(
            CURRENT_WEIGHTS,
            PROPOSED_WEIGHTS,
            percentage,
        )

        # Calculate daily portfolio returns
        portfolio_returns = calculate_portfolio_returns(
            asset_returns,
            weights,
        )

        # Calculate transition costs
        cost_results = calculate_transaction_cost(
            current_weights=CURRENT_WEIGHTS,
            new_weights=weights,
            portfolio_value=PORTFOLIO_VALUE,
            transaction_cost_rate=TRANSACTION_COST_RATE,
        )

        transaction_cost = cost_results["Transaction Cost"]

        # Calculate gross performance
        gross_return = calculate_annualized_return(
            portfolio_returns
        )

        gross_volatility = calculate_annualized_volatility(
            portfolio_returns
        )

        gross_sharpe = calculate_sharpe_ratio(
            portfolio_returns,
            risk_free_rate=RISK_FREE_RATE,
        )

        gross_drawdown = calculate_max_drawdown(
            portfolio_returns
        )

        # Calculate wealth after the one-time transition cost
        net_wealth = calculate_net_wealth(
            portfolio_returns=portfolio_returns,
            initial_value=PORTFOLIO_VALUE,
            transaction_cost=transaction_cost,
        )

        # Calculate net performance
        net_return = calculate_net_annualized_return(
            net_wealth=net_wealth,
            initial_value=PORTFOLIO_VALUE,
            observations=len(portfolio_returns),
        )

        net_drawdown = calculate_drawdown_from_wealth(
            net_wealth
        )

        results.append({
            "Transition Percentage": percentage,
            "Transaction Cost": transaction_cost,
            "Gross Annualized Return": gross_return,
            "Net Annualized Return": net_return,
            "Annualized Volatility": gross_volatility,
            "Ongoing Sharpe Ratio": gross_sharpe,
            "Gross Maximum Drawdown": gross_drawdown,
            "Net Maximum Drawdown": net_drawdown,
            "Ending Portfolio Value": net_wealth.iloc[-1],
        })

    results_df = pd.DataFrame(results)

    results_df.to_csv(OUTPUT_PATH, index=False)

    print("Net-of-cost performance analysis completed!")

    print("\nPerformance comparison:")

    print(
        results_df.to_string(
            index=False,
            formatters={
                "Transaction Cost": lambda x: f"₹{x:,.2f}",
                "Ending Portfolio Value": lambda x: f"₹{x:,.2f}",
                "Gross Annualized Return": lambda x: f"{x:.2%}",
                "Net Annualized Return": lambda x: f"{x:.2%}",
                "Annualized Volatility": lambda x: f"{x:.2%}",
                "Gross Maximum Drawdown": lambda x: f"{x:.2%}",
                "Net Maximum Drawdown": lambda x: f"{x:.2%}",
            },
        )
    )

    print(f"\nSaved results to: {OUTPUT_PATH}")

    return results_df


if __name__ == "__main__":
    analyze_net_performance()
