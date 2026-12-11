"""Write orders.csv: 30 made-up Nool orders, same file on every run.

Standard library only. The first rows are set by hand so every tricky case
from SPEC.md is in the data and actually tests something.
"""

from __future__ import annotations

import csv
import random
from decimal import Decimal
from pathlib import Path

SEED = 2026
ROWS = 30
COLUMNS = ("order_id", "customer_name", "governorate", "weight_kg", "order_total")

CUSTOMERS = (
    "Mariam Hassan",
    "Omar Ali",
    "Nour El-Din",
    "Layla Mahmoud",
    "Youssef Ahmed",
    "يوسف أحمد",
    "فاطمة حسن",
    "مريم علي",
    "عمر محمود",
    "سلمى إبراهيم",
)

GOVERNORATES = (
    "Cairo",
    "Giza",
    "Alexandria",
    "Qalyubia",
    "Sharqia",
    "Gharbia",
    "Dakahlia",
    "Beheira",
    "Monufia",
    "Aswan",
    "Luxor",
    "Qena",
    "Sohag",
    "Assiut",
    "Minya",
    "Red Sea",
    "Matrouh",
)

WEIGHTS = ("0.50", "1.00", "1.25", "1.50", "1.99", "2.00", "2.50", "3.25", "4.00")


def build_rows() -> list[dict[str, str]]:
    rng = random.Random(SEED)
    rows = []
    for number in range(1, ROWS + 1):
        # Most orders sit under the free shipping line, a few sit above it.
        if rng.random() < 0.75:
            total = Decimal(rng.randint(12000, 149900)) / 100
        else:
            total = Decimal(rng.randint(150000, 260000)) / 100
        rows.append(
            {
                "order_id": f"ORD-{number:03}",
                "customer_name": rng.choice(CUSTOMERS),
                "governorate": rng.choice(GOVERNORATES),
                "weight_kg": rng.choice(WEIGHTS),
                "order_total": f"{total:.2f}",
            }
        )

    # The tricky rows, fixed by hand.
    # ORD-001: weight exactly 2.0 kg, total under 1500 so free shipping cannot hide it.
    rows[0].update(governorate="Cairo", weight_kg="2.00", order_total="300.00")
    # ORD-002: one hundredth of a kilo over 2.0 -> one extra kilo.
    rows[1].update(governorate="Giza", weight_kg="2.01", order_total="300.00")
    # ORD-003: total exactly at the free shipping line.
    rows[2].update(governorate="Aswan", weight_kg="1.50", order_total="1500.00")
    # ORD-004: total one piastre under it.
    rows[3].update(governorate="Aswan", weight_kg="1.50", order_total="1499.99")
    # ORD-005: odd spacing and case, still Giza.
    rows[4].update(governorate="  gIZa  ", weight_kg="1.00", order_total="200.00")
    # ORD-006: a real governorate that is in no zone.
    rows[5].update(governorate="Damietta", weight_kg="1.00", order_total="200.00")
    # ORD-007: weight zero.
    rows[6].update(governorate="Cairo", weight_kg="0", order_total="300.00")
    # ORD-008: an invalid order whose total is above 1500 -> still an error.
    rows[7].update(governorate="Cairo", weight_kg="0.00", order_total="2000.00")
    return rows


def main() -> None:
    path = Path(__file__).with_name("orders.csv")
    with path.open("w", encoding="utf-8", newline="") as handle:
        # lineterminator="\n" keeps the file identical on every OS.
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(build_rows())
    print(f"wrote {path.name}: {ROWS} orders")


if __name__ == "__main__":
    main()
