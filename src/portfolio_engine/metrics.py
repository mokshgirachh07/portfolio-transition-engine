import numpy as np
import pandas as pd


def calculate_portfolio_returns(
    asset_returns: pd.DataFrame,
    weights: dict[str, float]
) -> pd.Series:

    if set(asset_returns.columns) != set(weights.keys()):
        raise ValueError("Assets and weights must match")

    weight_values = pd.Series(weights)

    if not np.isclose(weight_values.sum(), 1.0):
        raise ValueError("Portfolio weights must sum to 1")

    if (weight_values < 0).any():
        raise ValueError("Negative weights are not supported yet")

    weight_values = weight_values.reindex(asset_returns.columns)

    return asset_returns @ weight_values


def calculate_annualized_return(
    portfolio_returns: pd.Series
) -> float:

    n = len(portfolio_returns)

    if n == 0:
        raise ValueError("Returns cannot be empty")

    if (portfolio_returns <= -1).any():
        raise ValueError("Returns must be greater than -100%")

    total_growth = (1 + portfolio_returns).prod()

    return float(total_growth ** (252 / n) - 1)


def calculate_annualized_volatility(
    portfolio_returns: pd.Series
) -> float:

    if len(portfolio_returns) < 2:
        raise ValueError("At least two observations are required")

    return float(portfolio_returns.std() * np.sqrt(252))


def calculate_max_drawdown(
    portfolio_returns: pd.Series
) -> float:

    if len(portfolio_returns) == 0:
        raise ValueError("Returns cannot be empty")

    if (portfolio_returns <= -1).any():
        raise ValueError("Returns must be greater than -100%")

    portfolio_values = (1 + portfolio_returns).cumprod()

    portfolio_values = pd.concat([
        pd.Series([1.0]),
        portfolio_values.reset_index(drop=True)
    ])

    running_peak = portfolio_values.cummax()

    drawdowns = portfolio_values / running_peak - 1

    return float(drawdowns.min())


def calculate_sharpe_ratio(
    returns: pd.Series,
    risk_free_rate: float = 0.0,
    periods_per_year: int = 252
) -> float:
    """
    Calculate annualized Sharpe Ratio.

    risk_free_rate is an annual rate expressed as a decimal.
    Example: 0.04 means 4%.
    """

    returns = returns.dropna()

    if returns.empty:
        raise ValueError("Returns cannot be empty.")

    if periods_per_year <= 0:
        raise ValueError("Periods per year must be positive.")

    if risk_free_rate <= -1:
        raise ValueError("Risk-free rate must be greater than -100%.")

    daily_risk_free_rate = (
        (1 + risk_free_rate) ** (1 / periods_per_year)
    ) - 1

    excess_returns = returns - daily_risk_free_rate

    daily_volatility = returns.std()

    if daily_volatility == 0:
        raise ValueError("Sharpe Ratio is undefined for zero volatility.")

    sharpe_ratio = (
        excess_returns.mean() / daily_volatility
    ) * (periods_per_year ** 0.5)

    return float(sharpe_ratio)
