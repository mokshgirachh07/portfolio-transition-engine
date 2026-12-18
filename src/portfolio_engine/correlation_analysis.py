
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_PATH = PROJECT_ROOT / "data" / "processed" / "aligned_returns.csv"

CORRELATION_PATH = PROJECT_ROOT / "data" / "processed" / "correlation_matrix.csv"
COVARIANCE_PATH = PROJECT_ROOT / "data" / "processed" / "covariance_matrix.csv"

TRADING_DAYS = 252


def analyze_relationships():
    # Load aligned daily returns
    returns = pd.read_csv(
        INPUT_PATH,
        index_col="Date",
        parse_dates=True
    )

    # Calculate correlation between assets
    correlation_matrix = returns.corr()

    # Calculate daily covariance
    daily_covariance = returns.cov()

    # Convert daily covariance into annualized covariance
    annualized_covariance = daily_covariance * TRADING_DAYS

    # Save both matrices
    correlation_matrix.to_csv(CORRELATION_PATH)
    annualized_covariance.to_csv(COVARIANCE_PATH)

    print("Correlation and covariance analysis completed!")

    print("\nCorrelation Matrix:")
    print(correlation_matrix.round(4))

    print("\nAnnualized Covariance Matrix:")
    print(annualized_covariance.round(6))

    print(f"\nCorrelation saved to: {CORRELATION_PATH}")
    print(f"Covariance saved to: {COVARIANCE_PATH}")

    return correlation_matrix, annualized_covariance


if __name__ == "__main__":
    analyze_relationships()
