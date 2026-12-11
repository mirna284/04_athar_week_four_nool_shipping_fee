# SPEC — Nool shipping fee calculator

## What it does
Takes a governorate, a parcel weight in kilograms and an order total in EGP,
and returns what Nool charges to deliver that parcel in EGP. A command reads a
CSV of orders and prints the fee, or the reason there is none, for each one.

## Inputs and outputs
- Function: `shipping_fee(governorate: str, weight_kg: Decimal, order_total: Decimal) -> Decimal`
  - The fee always has 2 decimals (`60.00`, not `60.0`).
  - On a bad order it raises `ShippingError` and the error carries a code:
    `UNKNOWN_GOVERNORATE` or `INVALID_WEIGHT`.
- Command: `python shipping.py orders.csv`
  - The CSV is UTF-8 and has the columns `order_id, customer_name, governorate, weight_kg, order_total`.
  - One line per order: `ORD-001: 60.00 EGP`, or `ORD-005: ERROR UNKNOWN_GOVERNORATE`.
  - A weight or a total that is not a number prints `ORD-xxx: ERROR INVALID_NUMBER`.
  - One bad row prints its error line and the command goes on with the next row.

## Rules
1. Zone 1 costs 50 EGP: Cairo, Giza.
2. Zone 2 costs 65 EGP: Alexandria, Qalyubia, Sharqia, Gharbia, Dakahlia, Beheira, Monufia.
3. Zone 3 costs 85 EGP: Aswan, Luxor, Qena, Sohag, Assiut, Minya, Red Sea, Matrouh.
4. A governorate name matches whatever its upper/lower case and surrounding
   spaces. Any other name is `UNKNOWN_GOVERNORATE`.
5. The weight has to be above 0, otherwise `INVALID_WEIGHT`.
6. The base fee covers the first 2 kg, 2.0 kg included. Every extra kilo or part
   of a kilo costs 10 EGP more: `extra = 10 × ceil(weight − 2)`.
7. From 1500.00 EGP of order total the delivery is free: the fee is 0.00.
8. The two errors are checked first. An order with a bad governorate or a bad
   weight is an error even when its total is 1500.00 or more.
9. Every money value is a `Decimal`. No `float` anywhere in the module.

## Edge cases
- 2.0 kg exactly: no extra kilo.
- 2.01 kg: one extra kilo, so +10.
- Order total of exactly 1500.00: free.
- Order total of 1499.99: the zone fee applies as usual.
- `"  gIZa  "`: same as Giza.
- 0 kg and a negative weight: `INVALID_WEIGHT`.
- Damietta: a real governorate, but it is in no zone, so `UNKNOWN_GOVERNORATE`.
- 0 kg with a total of 2000.00: `INVALID_WEIGHT`, not a free order.

## Checks (input → expected output)
| # | Governorate | Weight (kg) | Order total | Expected |
|---|---|---|---|---|
| 1 | Cairo | 1.00 | 300.00 | 50.00 EGP |
| 2 | Giza | 2.00 | 300.00 | 50.00 EGP |
| 3 | Giza | 2.01 | 300.00 | 60.00 EGP |
| 4 | Alexandria | 3.01 | 500.00 | 85.00 EGP |
| 5 | Monufia | 2.50 | 1499.99 | 75.00 EGP |
| 6 | Aswan | 1.50 | 1500.00 | 0.00 EGP |
| 7 | Aswan | 1.50 | 1499.99 | 85.00 EGP |
| 8 | `"  gIZa  "` | 1.00 | 200.00 | 50.00 EGP |
| 9 | `"  CAIRO  "` | 2.01 | 1499.99 | 60.00 EGP |
| 10 | Damietta | 1.00 | 200.00 | UNKNOWN_GOVERNORATE |
| 11 | Cairo | 0 | 300.00 | INVALID_WEIGHT |
| 12 | Cairo | 0 | 2000.00 | INVALID_WEIGHT |
| 13 | Cairo | -1.50 | 300.00 | INVALID_WEIGHT |
| 14 | Matrouh | 4.00 | 1000.00 | 105.00 EGP |
