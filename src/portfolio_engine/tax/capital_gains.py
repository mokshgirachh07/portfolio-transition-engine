
from dataclasses import dataclass
from datetime import date

from .tax_lots import TaxLot


@dataclass
class RealizedGain:
    asset: str
    quantity_sold: float
    sale_price: float
    sale_proceeds: float
    cost_basis: float
    realized_gain: float
    holding_period: str


def calculate_realized_gain(
    tax_lot: TaxLot,
    quantity_sold: float,
    sale_price: float,
    sale_date: date,
) -> RealizedGain:

    if quantity_sold <= 0:
        raise ValueError("Quantity sold must be positive.")

    if quantity_sold > tax_lot.quantity:
        raise ValueError("Cannot sell more than the available quantity.")

    if sale_price < 0:
        raise ValueError("Sale price cannot be negative.")

    sale_proceeds = quantity_sold * sale_price
    cost_basis = quantity_sold * tax_lot.purchase_price
    realized_gain = sale_proceeds - cost_basis

    holding_period = tax_lot.holding_period_type(sale_date)

    return RealizedGain(
        asset=tax_lot.asset,
        quantity_sold=quantity_sold,
        sale_price=sale_price,
        sale_proceeds=sale_proceeds,
        cost_basis=cost_basis,
        realized_gain=realized_gain,
        holding_period=holding_period,
    )


if __name__ == "__main__":
    lot = TaxLot(
        asset="Bitcoin",
        quantity=0.5,
        purchase_price=30000,
        purchase_date=date(2024, 1, 1),
    )

    result = calculate_realized_gain(
        tax_lot=lot,
        quantity_sold=0.2,
        sale_price=60000,
        sale_date=date(2026, 1, 1),
    )

    print("Asset:", result.asset)
    print("Quantity sold:", result.quantity_sold)
    print("Sale proceeds:", result.sale_proceeds)
    print("Cost basis:", result.cost_basis)
    print("Realized gain:", result.realized_gain)
    print("Holding period:", result.holding_period)
