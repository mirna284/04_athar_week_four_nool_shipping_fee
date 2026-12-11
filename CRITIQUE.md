# CRITIQUE — Copilot on the Nool shipping fee calculator

Module: `shipping.py`. Built in three steps: spec first, then Plan mode, then
Agent (Interactive) twice, plus one pass for the data generator and one for the
tests. Every prompt is in PROMPTS.md.

## 1. What Copilot got right

1. **The money type and the round-up.**
   Code: `(weight - BASE_WEIGHT_KG).to_integral_value(rounding=ROUND_CEILING)` and `.quantize(CENTS)` on a `Decimal`.
   How I know: `python -m pytest` passes checks 2, 3 and 4 — 2.00 kg gives `50.00`,
   2.01 kg gives `60.00`, 3.01 kg in Alexandria gives `85.00`. The tests compare
   the text of the fee, so a float (`60.0`) or a missing `.00` would fail them.
2. **The order of the checks.**
   Code: the governorate lookup, then `if weight <= 0: raise`, then
   `if total >= FREE_SHIPPING_FROM: return Decimal("0.00")`.
   How I know: check 12 passes — 0 kg with a total of 2000.00 raises
   `INVALID_WEIGHT` instead of returning the free fee. Check 6 passes too: a
   total of exactly 1500.00 returns `0.00`.
3. **The name matching.**
   Code: `ZONE_FEES.get(governorate.strip().casefold())`.
   How I know: checks 8 and 9 pass — `"  gIZa  "` gives `50.00` and
   `"  CAIRO  "` with 2.01 kg gives `60.00`. Check 10 passes as well: Damietta
   raises `UNKNOWN_GOVERNORATE` even though it is a real governorate.
4. **A repeatable data file.**
   Code: `random.Random(SEED)` with `SEED = 2026`, and
   `path.open("w", encoding="utf-8", newline="")`.
   How I know: I ran `python make_data.py` twice and `orders.csv` came out the
   same both times, and the Arabic names show correctly in the terminal and in
   VS Code.

## 2. What Copilot got wrong

### Problem 1 — A parcel under 2 kg got a discount instead of the base fee

| Field | Details |
|---|---|
| Problem | `ceil(weight - 2)` is negative below 2 kg, so the extra-kilos line took money off the fee |
| Code | `extra_kg = (weight - Decimal("2")).to_integral_value(rounding=ROUND_CEILING)` with nothing keeping it at 0 or more |
| Input that showed it | Cairo, 0.50 kg, total 300.00 |
| Expected vs got | `50.00 EGP` vs `40.00 EGP` (one negative extra kilo at -10) |
| How I found it | The 0.5 kg row in orders.csv printed 40.00, and a Zone 1 parcel cannot be cheaper than the base fee |
| Why it matters | Every light parcel would be undercharged. The bug is quiet: 1.99 kg gives `40.00` too, and none of my checks were below 2 kg, so the tests could not see it |

### Problem 2 — A tricky row that tested nothing (make_data.py)

| Field | Details |
|---|---|
| Problem | The "weight exactly 2.00" row got a random total above 1500, so free shipping hid the weight rule |
| Code | `rows[0]["weight_kg"] = "2.00"` with the random `order_total` left as generated |
| Input that showed it | ORD-001 came out as `0.00 EGP` |
| Expected vs got | A row whose fee depends on the 2.0 kg rule (`50.00`) vs a row that is always free |
| How I found it | Copilot said all eight tricky rows were in. I worked out the expected fee of each one by hand and ORD-001 did not depend on the weight at all |
| Why it matters | If the 2.0 kg boundary were wrong (say +10 at exactly 2.00 kg), this row would still print 0.00 and the mistake would pass |

### Problem 3 — Looks right, crashes on Windows: no encoding

| Field | Details |
|---|---|
| Problem | The CSV was opened without `encoding="utf-8"` |
| Code | `open(path, newline="") as handle` |
| Input that showed it | `python shipping.py orders.csv` on Windows with Python 3.13; ORD-001 has the Arabic name عمر محمود |
| Expected vs got | 30 fee lines vs `UnicodeDecodeError: 'charmap' codec can't decode byte ...` and no lines at all |
| How I found it | The command worked on my Linux machine and failed on my Windows one; the traceback pointed at the `open` call |
| Why it matters | Python on Windows reads files as cp1252 by default before 3.15, and this file is full of Arabic names. The rules file says UTF-8, but instruction files do not reach every mode in the editor |

### Problem 4 — One bad number stopped the whole run

| Field | Details |
|---|---|
| Problem | Only `ShippingError` was caught, and the `Decimal(...)` calls sat outside the `try`, so one bad cell ended the program |
| Code | `Decimal(row["weight_kg"])` outside the `try`, with `except ShippingError` only |
| Input that showed it | bad.csv: ORD-901 with weight `abc`, then ORD-902 (Giza, 1.0 kg, 300.00) |
| Expected vs got | `ORD-901: ERROR INVALID_NUMBER` then `ORD-902: 50.00 EGP` vs a traceback and nothing for ORD-902 |
| How I found it | SPEC.md says a bad row prints an error line and the command carries on. orders.csv has no bad numbers, so I made bad.csv to try it |
| Why it matters | In a file of 500 orders, one typo in row 3 means no fee for the 497 orders after it |

### Problem 5 — Right numbers, wrong line

| Field | Details |
|---|---|
| Problem | The command printed only the fee, without the order id or the EGP label |
| Code | `print(fee)` |
| Input that showed it | `python shipping.py orders.csv` |
| Expected vs got | `ORD-001: 50.00 EGP` vs `50.00` |
| How I found it | `test_command_on_orders_csv` failed on `lines[0] == "ORD-001: 50.00 EGP"` |
| Why it matters | Nobody can tell which order a fee belongs to, and if one row is dropped every fee after it lines up with the wrong order |

## 3. What I had to change

| # | Change | Why (problem no.) | How I checked it | File |
|---|---|---|---|---|
| 1 | Kept `extra_kg` at 0 or more before adding it | 1 | Cairo 0.50 kg now gives `50.00`; no order in orders.csv prints less than its zone base fee | shipping.py |
| 2 | Set ORD-001's order_total to 300.00 in make_data.py | 2 | Re-ran make_data.py: ORD-001 is Cairo, 2.00 kg, 300.00 and prints `50.00 EGP`; no other row changed | make_data.py |
| 3 | `open(path, encoding="utf-8", newline="")` | 3 | `python shipping.py orders.csv` prints 30 lines on Windows, Arabic names included | shipping.py |
| 4 | Moved the `Decimal(...)` calls inside the `try` and caught `InvalidOperation` | 4 | `python shipping.py bad.csv` prints the error for ORD-901 and then `ORD-902: 50.00 EGP` | shipping.py |
| 5 | Print `ORD-xxx: <fee> EGP` and `ORD-xxx: ERROR <code>` | 5 | `python -m pytest`: 17 passed | shipping.py |

Other things I did myself, not fixes:
- Wrote `main()` and the `if __name__ == "__main__":` block, and made a missing
  argument print a usage line instead of a traceback.
- Added `.gitignore` for `__pycache__/` and `.pytest_cache/`.

### Changes to SPEC.md or the tests after I started building
- **SPEC.md:** no changes after I started building. The `INVALID_NUMBER` rule was
  in the spec before the code, so problem 4 was a coding mistake and not a
  missing rule.
- **Tests:** none. The 17 tests are the 14 checks from SPEC.md plus three more:
  the fee is a `Decimal` with two decimals, and one command test per CSV.

## 4. Reflection

- I would trust Copilot again for a small calculation with a clear spec: it got
  the `Decimal` type, the ceiling and the order of the checks right the first
  time, and the boundary checks passed without a change.
- I would not trust it for file reading and printing without running the thing.
  The encoding, the missing order id and the crash on a bad number were all in
  code that looked fine.
- A boundary I have no test for is a boundary I do not know works. The
  negative-extra-kilo bug sat in plain sight because every check I wrote was at
  or above 2 kg. The next version of SPEC.md gets a check for 0.50 kg.
- Two lines I would add to SPEC.md: "A weight under 2 kg never costs less than
  the zone base fee", and "Open the CSV with `encoding=\"utf-8\"`".
