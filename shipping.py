"""Nool shipping fee calculator.

Works out the delivery fee in EGP for an order from the destination
governorate, the parcel weight in kg and the order total in EGP.

Run it on a CSV of orders:

    python shipping.py orders.csv
"""

from __future__ import annotations

import csv
import sys
from decimal import ROUND_CEILING, Decimal, InvalidOperation

BASE_WEIGHT_KG = Decimal("2")
EXTRA_KG_FEE = Decimal("10")
FREE_SHIPPING_FROM = Decimal("1500.00")
CENTS = Decimal("0.01")

# governorate name (lower case) -> zone base fee
ZONE_FEES: dict[str, Decimal] = {}
for _fee_text, _names in (
    ("50", ("Cairo", "Giza")),
    (
        "65",
        ("Alexandria", "Qalyubia", "Sharqia", "Gharbia", "Dakahlia", "Beheira", "Monufia"),
    ),
    (
        "85",
        ("Aswan", "Luxor", "Qena", "Sohag", "Assiut", "Minya", "Red Sea", "Matrouh"),
    ),
):
    for _name in _names:
        ZONE_FEES[_name.casefold()] = Decimal(_fee_text)


class ShippingError(Exception):
    """An order that cannot be priced. The code says why."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def shipping_fee(
    governorate: str, weight_kg: Decimal, order_total: Decimal
) -> Decimal:
    """Return the Nool shipping fee in EGP, with 2 decimals.

    Raises ShippingError("UNKNOWN_GOVERNORATE") when the governorate is not in
    any zone, and ShippingError("INVALID_WEIGHT") when the weight is not above
    zero. Both checks come before the free shipping rule.
    """
    base_fee = ZONE_FEES.get(governorate.strip().casefold())
    if base_fee is None:
        raise ShippingError("UNKNOWN_GOVERNORATE")

    weight = Decimal(weight_kg)
    total = Decimal(order_total)

    if weight <= 0:
        raise ShippingError("INVALID_WEIGHT")

    if total >= FREE_SHIPPING_FROM:
        return Decimal("0.00")

    extra_kg = (weight - BASE_WEIGHT_KG).to_integral_value(rounding=ROUND_CEILING)
    if extra_kg < 0:
        extra_kg = Decimal("0")

    return (base_fee + extra_kg * EXTRA_KG_FEE).quantize(CENTS)


def price_file(path: str) -> int:
    """Print one line per order in the CSV at path. A bad row never stops the run."""
    try:
        handle = open(path, encoding="utf-8", newline="")
    except OSError as error:
        print(f"cannot read {path}: {error}", file=sys.stderr)
        return 1

    with handle:
        for row in csv.DictReader(handle):
            order_id = (row.get("order_id") or "").strip()
            try:
                fee = shipping_fee(
                    row["governorate"],
                    Decimal((row["weight_kg"] or "").strip()),
                    Decimal((row["order_total"] or "").strip()),
                )
            except ShippingError as error:
                print(f"{order_id}: ERROR {error.code}")
            except (InvalidOperation, KeyError, TypeError, AttributeError):
                print(f"{order_id}: ERROR INVALID_NUMBER")
            else:
                print(f"{order_id}: {fee} EGP")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: python shipping.py <orders.csv>", file=sys.stderr)
        return 2
    return price_file(argv[1])


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
