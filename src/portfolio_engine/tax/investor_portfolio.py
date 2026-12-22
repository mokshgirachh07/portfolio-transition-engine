
from dataclasses import dataclass


@dataclass
class AssetHolding:
    asset: str
    quantity: float
    current_price: float

    def __post_init__(self):
        if not self.asset:
            raise ValueError("Asset name cannot be empty.")

        if self.quantity < 0:
            raise ValueError("Quantity cannot be negative.")

        if self.current_price <= 0:
            raise ValueError("Current price must be positive.")

    @property
    def market_value(self) -> float:
        return self.quantity * self.current_price


@dataclass
class InvestorPortfolio:
    holdings: dict[str, AssetHolding]

    @property
    def total_value(self) -> float:
        return sum(
            holding.market_value
            for holding in self.holdings.values()
        )

    def get_current_weights(self) -> dict[str, float]:
        total = self.total_value

        if total <= 0:
            raise ValueError("Portfolio value must be positive.")

        return {
            asset: holding.market_value / total
            for asset, holding in self.holdings.items()
        }



if __name__ == "__main__":

    portfolio = InvestorPortfolio(
        holdings={
            "Bitcoin": AssetHolding("Bitcoin", 2.0, 100000),
            "Gold": AssetHolding("Gold", 3000, 100),
            "Copper": AssetHolding("Copper", 1000, 100),
            "Equity": AssetHolding("Equity", 1000, 400),
        }
    )

    print("Portfolio value:", portfolio.total_value)
    print("Current allocation:")

    for asset, weight in portfolio.get_current_weights().items():
        print(f"{asset}: {weight:.2%}")

