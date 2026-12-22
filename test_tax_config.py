from portfolio_engine.tax.tax_config import (
    SAMPLE_TAXPAYER,
    ORDINARY_TAX_BRACKETS,
    LONG_TERM_CAPITAL_GAINS_THRESHOLDS,
)

print("Taxpayer profile:")
print(SAMPLE_TAXPAYER)

print("\nOrdinary tax brackets:")
print(ORDINARY_TAX_BRACKETS["single"])

print("\nLong-term capital gains thresholds:")
print(LONG_TERM_CAPITAL_GAINS_THRESHOLDS["single"])