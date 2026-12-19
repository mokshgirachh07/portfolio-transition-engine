
import numpy as np
import pandas as pd


def calculate_portfolio_returns(
    asset_returns: pd.DataFrame,
    weights: dict[str, float]
) -> pd.Series:
    """
    Calculate daily portfolio returns using asset returns and portfolio weights.

    Parameters
    ----------
    asset_returns : pd.DataFrame
        DataFrame containing daily returns for each asset.
        Each column represents one asset.

    weights : dict[str, float]
        Dictionary containing asset names and their portfolio weights.
        Example:
        {
            "Bitcoin": 0.20,
            "Gold": 0.30,
            "Copper": 0.10,
            "Equity": 0.40
        }

    Returns
    -------
    pd.Series
        Daily portfolio returns.

    Notes
    -----
    Assumes constant portfolio weights, meaning the portfolio is
    rebalanced to the target weights each observation period.

    Transaction costs, taxes, and cash flows are not included.
    """

    # Check whether the DataFrame is empty
    if asset_returns.empty:
        raise ValueError("Asset returns cannot be empty.")

    # Check whether weights are provided
    if not weights:
        raise ValueError("Portfolio weights cannot be empty.")

    # Ensure all asset columns have corresponding weights
    if set(asset_returns.columns) != set(weights.keys()):
        raise ValueError(
            "Asset columns and weight keys must match exactly."
        )

    # Check for missing return values
    if asset_returns.isna().any().any():
        raise ValueError(
            "Asset returns contain missing values. "
            "Align the return data before calculating portfolio returns."
        )

    # Check for invalid weights
    if not all(np.isfinite(weight) for weight in weights.values()):
        raise ValueError("Portfolio weights must be finite numbers.")

    # Check whether weights sum to 1
    if not np.isclose(sum(weights.values()), 1.0):
        raise ValueError(
            "Portfolio weights must sum to 1."
        )

    # Check for negative weights
    if any(weight < 0 for weight in weights.values()):
        raise ValueError(
            "Negative weights are not allowed in this portfolio."
        )

    # Arrange weights in the same order as DataFrame columns
    ordered_weights = pd.Series(
        weights,
        dtype=float
    ).reindex(asset_returns.columns)

    # Calculate daily portfolio returns
    portfolio_returns = asset_returns @ ordered_weights

    portfolio_returns.name = "Portfolio Return"

    return portfolio_returns
