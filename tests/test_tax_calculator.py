
from datetime import date

import pytest

from portfolio_engine.tax.tax_config import TaxpayerProfile
from portfolio_engine.tax.tax_lots import TaxLot
from portfolio_engine.tax.capital_gains import calculate_realized_gain
from portfolio_engine.tax.tax_calculator import (
    calculate_capital_gains_tax,
    calculate_ordinary_tax,
)


def create_taxpayer():
    return TaxpayerProfile(
        filing_status="single",
        ordinary_taxable_income=100000,
        tax_year=2026,
    )


def test_long_term_capital_gain_tax():
    taxpayer = create_taxpayer()

    lot = TaxLot(
        asset="Bitcoin",
        quantity=1.0,
        purchase_price=30000,
        purchase_date=date(2024, 1, 1),
    )

    gain = calculate_realized_gain(
        lot, 1.0, 60000, date(2026, 1, 1)
    )

    result = calculate_capital_gains_tax(taxpayer, [gain])

    assert result["long_term_gain"] == 30000
    assert result["short_term_gain"] == 0
    assert result["long_term_tax"] == 4500
    assert result["incremental_tax"] == 4500


def test_short_term_capital_gain():
    taxpayer = create_taxpayer()

    lot = TaxLot(
        asset="Bitcoin",
        quantity=1.0,
        purchase_price=30000,
        purchase_date=date(2026, 1, 1),
    )

    gain = calculate_realized_gain(
        lot, 1.0, 40000, date(2026, 6, 1)
    )

    result = calculate_capital_gains_tax(taxpayer, [gain])

    expected_tax = (
        calculate_ordinary_tax(110000, "single")
        - calculate_ordinary_tax(100000, "single")
    )

    assert result["short_term_gain"] == 10000
    assert result["long_term_gain"] == 0
    assert result["incremental_tax"] == pytest.approx(expected_tax)


def test_capital_loss_deduction():
    taxpayer = create_taxpayer()

    lot = TaxLot(
        asset="Bitcoin",
        quantity=1.0,
        purchase_price=40000,
        purchase_date=date(2024, 1, 1),
    )

    loss = calculate_realized_gain(
        lot, 1.0, 35000, date(2026, 1, 1)
    )

    result = calculate_capital_gains_tax(taxpayer, [loss])

    assert result["long_term_gain"] == -5000
    assert result["capital_loss_deduction"] == 3000
    assert result["incremental_tax"] < 0


def test_short_term_loss_offsets_long_term_gain():
    taxpayer = create_taxpayer()

    short_term_lot = TaxLot(
        "Bitcoin", 1.0, 40000, date(2026, 1, 1)
    )

    long_term_lot = TaxLot(
        "Gold", 1.0, 30000, date(2024, 1, 1)
    )

    short_term_loss = calculate_realized_gain(
        short_term_lot, 1.0, 30000, date(2026, 6, 1)
    )

    long_term_gain = calculate_realized_gain(
        long_term_lot, 1.0, 40000, date(2026, 1, 1)
    )

    result = calculate_capital_gains_tax(
        taxpayer,
        [short_term_loss, long_term_gain],
    )

    assert result["short_term_gain"] == 0
    assert result["long_term_gain"] == 0
    assert result["incremental_tax"] == 0
