
from dataclasses import dataclass
from datetime import date


@dataclass
class TaxLot:
    asset: str
    quantity: float
    purchase_price: float
    purchase_date: date

    def __post_init__(self):
        if not self.asset:
            raise ValueError("Asset name cannot be empty.")

        if self.quantity <= 0:
            raise ValueError("Quantity must be positive.")

        if self.purchase_price <= 0:
            raise ValueError("Purchase price must be positive.")

        if self.purchase_date > date.today():
            raise ValueError("Purchase date cannot be in the future.")

    @property
    def cost_basis(self) -> float:
        return self.quantity * self.purchase_price

    def holding_period_type(self, sale_date: date) -> str:
        if sale_date < self.purchase_date:
            raise ValueError("Sale date cannot be before purchase date.")

        holding_days = (sale_date - self.purchase_date).days

        if holding_days > 365:
            return "long_term"

        return "short_term"


if __name__ == "__main__":
    lot = TaxLot(
        asset="Bitcoin",
        quantity=0.5,
        purchase_price=30000,
        purchase_date=date(2024, 1, 1),
    )

    sale_date = date(2026, 1, 1)

    print("Asset:", lot.asset)
    print("Cost basis:", lot.cost_basis)
    print("Holding period:", lot.holding_period_type(sale_date))
