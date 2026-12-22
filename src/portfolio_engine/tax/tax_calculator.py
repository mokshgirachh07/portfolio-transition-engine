
from .tax_config import (
    TaxpayerProfile,
    ORDINARY_TAX_BRACKETS,
    LONG_TERM_CAPITAL_GAINS_THRESHOLDS,
)
from .capital_gains import RealizedGain


CAPITAL_LOSS_DEDUCTION_LIMIT = 3000.0


def calculate_ordinary_tax(
    taxable_income: float,
    filing_status: str,
) -> float:
    if filing_status not in ORDINARY_TAX_BRACKETS:
        raise ValueError("Invalid filing status.")

    if taxable_income < 0:
        raise ValueError("Taxable income cannot be negative.")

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
    if filing_status not in LONG_TERM_CAPITAL_GAINS_THRESHOLDS:
        raise ValueError("Invalid filing status.")

    if ordinary_income < 0 or long_term_gain < 0:
        raise ValueError("Income and gains cannot be negative.")

    thresholds = LONG_TERM_CAPITAL_GAINS_THRESHOLDS[filing_status]

    zero_limit = thresholds["zero_percent_max"]
    fifteen_limit = thresholds["fifteen_percent_max"]

    # Ordinary income fills the lower tax brackets first.
    zero_space = max(zero_limit - ordinary_income, 0)
    zero_gain = min(long_term_gain, zero_space)

    remaining_gain = long_term_gain - zero_gain

    fifteen_space = max(
        fifteen_limit - max(ordinary_income, zero_limit),
        0,
    )

    fifteen_gain = min(remaining_gain, fifteen_space)
    twenty_gain = remaining_gain - fifteen_gain

    return fifteen_gain * 0.15 + twenty_gain * 0.20


def net_capital_gains(
    short_term_gain: float,
    long_term_gain: float,
) -> tuple[float, float, float]:

    # Short-term loss offsets long-term gain.
    if short_term_gain < 0 and long_term_gain > 0:
        offset = min(-short_term_gain, long_term_gain)
        short_term_gain += offset
        long_term_gain -= offset

    # Long-term loss offsets short-term gain.
    elif long_term_gain < 0 and short_term_gain > 0:
        offset = min(-long_term_gain, short_term_gain)
        long_term_gain += offset
        short_term_gain -= offset

    # Calculate the remaining net capital loss.
    total_net_gain = short_term_gain + long_term_gain

    total_loss = max(-total_net_gain, 0)

    return short_term_gain, long_term_gain, total_loss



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

    short_term_gain, long_term_gain, total_loss = net_capital_gains(
        short_term_gain,
        long_term_gain,
    )

    # For a net capital loss, only up to $3,000 can generally
    # be deducted against ordinary income in this simplified model.
    capital_loss_deduction = min(
        total_loss,
        CAPITAL_LOSS_DEDUCTION_LIMIT,
    )

    taxable_ordinary_income = max(
        taxpayer.ordinary_taxable_income
        + max(short_term_gain, 0)
        - capital_loss_deduction,
        0,
    )

    # Tax before selling any assets.
    baseline_tax = calculate_ordinary_tax(
        taxpayer.ordinary_taxable_income,
        taxpayer.filing_status,
    )

    # Ordinary tax after accounting for short-term gains/losses.
    ordinary_tax_after_sale = calculate_ordinary_tax(
        taxable_ordinary_income,
        taxpayer.filing_status,
    )

    # Long-term gains are stacked above ordinary taxable income.
    long_term_tax = calculate_long_term_tax(
        taxable_ordinary_income,
        max(long_term_gain, 0),
        taxpayer.filing_status,
    )

    total_tax_after_sale = ordinary_tax_after_sale + long_term_tax

    incremental_tax = total_tax_after_sale - baseline_tax

    return {
        "short_term_gain": short_term_gain,
        "long_term_gain": long_term_gain,
        "capital_loss_deduction": capital_loss_deduction,
        "baseline_tax": baseline_tax,
        "ordinary_tax_after_sale": ordinary_tax_after_sale,
        "long_term_tax": long_term_tax,
        "total_tax_after_sale": total_tax_after_sale,
        "incremental_tax": incremental_tax,
    }
