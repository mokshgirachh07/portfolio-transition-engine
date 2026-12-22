
from datetime import date

from .tax_lots import TaxLot
from .capital_gains import calculate_realized_gain, RealizedGain


def sell_fifo(
    tax_lots: list[TaxLot],
    quantity_to_sell: float,
    sale_price: float,
    sale_date: date,
) -> tuple[list[RealizedGain], list[TaxLot]]:

    if quantity_to_sell <= 0:
        raise ValueError("Quantity to sell must be positive.")

    if not tax_lots:
        raise ValueError("No tax lots available.")

    available_quantity = sum(lot.quantity for lot in tax_lots)

    if quantity_to_sell > available_quantity:
        raise ValueError("Insufficient quantity available.")

    sorted_lots = sorted(
        tax_lots,
        key=lambda lot: lot.purchase_date
    )

    remaining_to_sell = quantity_to_sell
    realized_gains = []
    remaining_lots = []

    for lot in sorted_lots:

        if remaining_to_sell <= 0:
            remaining_lots.append(lot)
            continue

        quantity_sold = min(lot.quantity, remaining_to_sell)

        gain = calculate_realized_gain(
            tax_lot=lot,
            quantity_sold=quantity_sold,
            sale_price=sale_price,
            sale_date=sale_date,
        )

        realized_gains.append(gain)

        remaining_quantity = lot.quantity - quantity_sold

        if remaining_quantity > 0:
            remaining_lots.append(
                TaxLot(
                    asset=lot.asset,
                    quantity=remaining_quantity,
                    purchase_price=lot.purchase_price,
                    purchase_date=lot.purchase_date,
                )
            )

        remaining_to_sell -= quantity_sold

    return realized_gains, remaining_lots


if __name__ == "__main__":

    lots = [
        TaxLot("Bitcoin", 0.2, 25000, date(2024, 1, 1)),
        TaxLot("Bitcoin", 0.3, 35000, date(2024, 6, 1)),
        TaxLot("Bitcoin", 0.5, 40000, date(2025, 1, 1)),
    ]

    gains, remaining = sell_fifo(
        tax_lots=lots,
        quantity_to_sell=0.4,
        sale_price=60000,
        sale_date=date(2026, 12, 1),
    )

    print("Realized gains:")

    for gain in gains:
        print(
            gain.quantity_sold,
            gain.cost_basis,
            gain.realized_gain,
            gain.holding_period,
        )

    print("\nRemaining holdings:")

    for lot in remaining:
        print(lot.quantity, lot.purchase_price, lot.purchase_date)
