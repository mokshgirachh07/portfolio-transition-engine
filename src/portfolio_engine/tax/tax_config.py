
from dataclasses import dataclass
from typing import Literal


FilingStatus = Literal[
    "single",
    "married_filing_jointly",
    "married_filing_separately",
    "head_of_household",
]


@dataclass
class TaxpayerProfile:
    """
    Configurable US federal taxpayer information.

    ordinary_taxable_income is taxable income BEFORE
    adding capital gains from the portfolio transition.
    """

    filing_status: FilingStatus
    ordinary_taxable_income: float
    tax_year: int = 2026

    # Optional settings for future tax-model extensions
    state: str | None = None
    include_niit: bool = False

    def __post_init__(self):

        valid_statuses = {
            "single",
            "married_filing_jointly",
            "married_filing_separately",
            "head_of_household",
        }

        if self.filing_status not in valid_statuses:
            raise ValueError("Invalid filing status.")

        if self.ordinary_taxable_income < 0:
            raise ValueError(
                "Ordinary taxable income cannot be negative."
            )

        if self.tax_year < 2000:
            raise ValueError("Invalid tax year.")


# 2026 US federal ordinary income tax brackets.
# Each entry: (upper income limit, marginal rate).

ORDINARY_TAX_BRACKETS = {

    "single": [
        (12400, 0.10),
        (50400, 0.12),
        (105700, 0.22),
        (201775, 0.24),
        (256225, 0.32),
        (640600, 0.35),
        (float("inf"), 0.37),
    ],

    "married_filing_jointly": [
        (24800, 0.10),
        (100800, 0.12),
        (211400, 0.22),
        (403550, 0.24),
        (512450, 0.32),
        (768700, 0.35),
        (float("inf"), 0.37),
    ],

    "married_filing_separately": [
        (12400, 0.10),
        (50400, 0.12),
        (105700, 0.22),
        (201775, 0.24),
        (256225, 0.32),
        (384350, 0.35),
        (float("inf"), 0.37),
    ],

    "head_of_household": [
        (17700, 0.10),
        (67450, 0.12),
        (105700, 0.22),
        (201750, 0.24),
        (256200, 0.32),
        (640600, 0.35),
        (float("inf"), 0.37),
    ],
}


# 2026 long-term capital-gains thresholds.
# Values are the top of the 0% and 15% income bands.

LONG_TERM_CAPITAL_GAINS_THRESHOLDS = {
    "single": {
        "zero_percent_max": 49450,
        "fifteen_percent_max": 545500,
    },

    "married_filing_jointly": {
        "zero_percent_max": 98900,
        "fifteen_percent_max": 613700,
    },

    "married_filing_separately": {
        "zero_percent_max": 49450,
        "fifteen_percent_max": 306850,
    },

    "head_of_household": {
        "zero_percent_max": 66200,
        "fifteen_percent_max": 579600,
    },
}


# Sample profile for development and testing.
# Replace these values with configurable user inputs.

SAMPLE_TAXPAYER = TaxpayerProfile(
    filing_status="single",
    ordinary_taxable_income=100000,
    tax_year=2026,
)
