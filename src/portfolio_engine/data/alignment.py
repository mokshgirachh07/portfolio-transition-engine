
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[3]

INPUT_PATH = PROJECT_ROOT / "data" / "processed" / "simple_returns.csv"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "aligned_returns.csv"


def align_returns():
    # Load the individual asset returns
    returns = pd.read_csv(
        INPUT_PATH,
        index_col="Date",
        parse_dates=True
    )

    # Keep only dates where every asset has a valid return
    aligned_returns = returns.dropna(how="any")

    # Save the aligned dataset
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    aligned_returns.to_csv(OUTPUT_PATH, index_label="Date")

    print("Return alignment completed!")

    print("\nOriginal shape:", returns.shape)
    print("Aligned shape:", aligned_returns.shape)

    print("\nMissing values after alignment:")
    print(aligned_returns.isna().sum())

    print("\nAligned dataset preview:")
    print(aligned_returns.head())

    return aligned_returns


if __name__ == "__main__":
    align_returns()
