
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

TRANSITION_PATH = PROCESSED_DIR / "transition_analysis.csv"
COST_PATH = PROCESSED_DIR / "cost_analysis.csv"

OUTPUT_PATH = PROCESSED_DIR / "net_transition_analysis.csv"


def analyze_net_transition():

    # Load portfolio performance results
    transition_df = pd.read_csv(TRANSITION_PATH)

    # Load transaction cost results
    cost_df = pd.read_csv(COST_PATH)

    # Merge both datasets using transition percentage
    combined_df = pd.merge(
        transition_df,
        cost_df,
        on="Transition Percentage",
        how="inner",
        validate="one_to_one",
    )

    if combined_df.empty:
        raise ValueError("No matching transition levels found.")

    # Calculate transaction cost as a percentage of portfolio value
    combined_df["Transaction Cost Percentage"] = (
        combined_df["Transaction Cost"]
        / (
            combined_df["Transaction Cost"]
            + combined_df["Portfolio Value After Cost"]
        )
    ) * 100

    # Save the combined analysis
    combined_df.to_csv(OUTPUT_PATH, index=False)

    print("Net transition analysis completed!")

    print("\nCombined transition analysis:")

    columns_to_display = [
        "Transition Percentage",
        "Annualized Return",
        "Annualized Volatility",
        "Sharpe Ratio",
        "Maximum Drawdown",
        "Transaction Cost",
        "Transaction Cost Percentage",
        "Portfolio Value After Cost",
    ]

    print(
        combined_df[columns_to_display].to_string(index=False)
    )

    print(f"\nSaved results to: {OUTPUT_PATH}")

    return combined_df


if __name__ == "__main__":
    analyze_net_transition()
