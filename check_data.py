
import pandas as pd

df = pd.read_csv(
    "data/processed/simple_returns.csv",
    index_col="Date",
    parse_dates=True
)

print("Total observations:", len(df))

print("\nAvailable observations per asset:")
print(df.count())

print("\nMissing percentage:")
print((df.isna().mean() * 100).round(2))

print("\nFirst valid date for each asset:")
print(df.apply(lambda col: col.first_valid_index()))

print("\nLast valid date for each asset:")
print(df.apply(lambda col: col.last_valid_index()))
