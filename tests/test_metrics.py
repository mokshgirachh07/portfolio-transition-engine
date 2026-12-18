import pandas as pd
import pytest

from portfolio_engine.metrics import (
    calculate_portfolio_returns,
    calculate_annualized_return,
    calculate_annualized_volatility,
    calculate_max_drawdown,
)


def test_portfolio_returns():

    returns = pd.DataFrame({
        "Bitcoin": [0.02, -0.01],
        "Gold": [0.005, 0.002],
    })

    weights = {
        "Bitcoin": 0.4,
        "Gold": 0.6,
    }

    result = calculate_portfolio_returns(returns, weights)

    assert result.iloc[0] == pytest.approx(0.011)
    assert result.iloc[1] == pytest.approx(-0.0028)


def test_weights_must_sum_to_one():

    returns = pd.DataFrame({
        "Bitcoin": [0.02],
        "Gold": [0.005],
    })

    weights = {
        "Bitcoin": 0.4,
        "Gold": 0.4,
    }

    with pytest.raises(ValueError):
        calculate_portfolio_returns(returns, weights)


def test_annualized_return():

    returns = pd.Series([0.01] * 252)

    result = calculate_annualized_return(returns)

    assert result == pytest.approx(1.01 ** 252 - 1)


def test_annualized_volatility():

    returns = pd.Series([0.01, -0.01, 0.02, -0.02])

    expected = returns.std() * (252 ** 0.5)

    result = calculate_annualized_volatility(returns)

    assert result == pytest.approx(expected)


def test_max_drawdown():

    returns = pd.Series([0.10, -0.20, 0.05])

    result = calculate_max_drawdown(returns)

    assert result == pytest.approx(-0.20)