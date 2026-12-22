
from .tax_config import (
    TaxpayerProfile,
    ORDINARY_TAX_BRACKETS,
    LONG_TERM_CAPITAL_GAINS_THRESHOLDS,
)
from .capital_gains import RealizedGain


def calculate_ordinary_tax(taxable_income: float, filing_status: str) -> float:
    brackets = ORDINARY_TAX_BRACKETS[filing_status]

    tax = 0.0
    previous_limit = 0.0

    for upper_limit, rate in brackets:
        taxable_in_bracket = min(
            max(taxable_income - previous_limit, 0),
            upper_limit - previous_limit,
        )

        tax += taxable_in_bracket * rate
        previous_limit = upper_limit

        if taxable_income <= upper_limit:
            break

    return tax


def calculate_long_term_tax(
    ordinary_income: float,
    long_term_gain: float,
    filing_status: str,
) -> float:
    thresholds = LONG_TERM_CAPITAL_GAINS_THRESHOLDS[filing_status]

    zero_limit = thresholds["zero_percent_max"]
    fifteen_limit = thresholds["fifteen_percent_max"]

    remaining_gain = long_term_gain
    tax = 0.0

    zero_space = max(zero_limit - ordinary_income, 0)
    zero_gain = min(remaining_gain, zero_space)

    remaining_gain -= zero_gain

    fifteen_space = max(fifteen_limit - max(ordinary_income, zero_limit), 0)
    fifteen_gain = min(remaining_gain, fifteen_space)

    tax += fifteen_gain * 0.15
    remaining_gain -= fifteen_gain

    tax += remaining_gain * 0.20

    return tax


def calculate_capital_gains_tax(
    taxpayer: TaxpayerProfile,
    realized_gains: list[RealizedGain],
) -> dict:

    short_term_gain = sum(
        gain.realized_gain
        for gain in realized_gains
        if gain.holding_period == "short_term"
    )

    long_term_gain = sum(
        gain.realized_gain
        for gain in realized_gains
        if gain.holding_period == "long_term"
    )

    total_taxable_income = max(
        taxpayer.ordinary_taxable_income + short_term_gain,
        0,
    )

    ordinary_tax = calculate_ordinary_tax(
        total_taxable_income,
        taxpayer.filing_status,
    )

    long_term_tax = calculate_long_term_tax(
        total_taxable_income,
        max(long_term_gain, 0),
        taxpayer.filing_status,
    )

    return {
        "short_term_gain": short_term_gain,
        "long_term_gain": long_term_gain,
        "ordinary_tax": ordinary_tax,
        "long_term_tax": long_term_tax,
        "total_tax": ordinary_tax + long_term_tax,
    }
