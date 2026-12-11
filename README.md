# 04_athar_week_four_nool_shipping_fee
Week 4 task: a small Python module built with GitHub Copilot, then critiqued.
Python 3.11+, standard library only (pytest is used for the tests).

## How to run

1. **Generate the data:** `python make_data.py`
   Writes `orders.csv`: 30 made-up orders, UTF-8, fixed seed, every tricky row included.
2. **Run the module:** `python shipping.py orders.csv`
   Prints one line per order, e.g. `ORD-001: 50.00 EGP` or `ORD-006: ERROR UNKNOWN_GOVERNORATE`.
   To see a bad number reported without stopping the run: `python shipping.py bad.csv`
3. **Run the tests:** `python -m pip install pytest` (once), then `python -m pytest`

## Files

| File | What it holds |
|---|---|
| SPEC.md | The specification, written before the code |
| .github/copilot-instructions.md | The rules file for Copilot |
| make_data.py, orders.csv | The data generator and the data it writes |
| shipping.py | The module: `shipping_fee()` and the CSV command |
| tests/test_shipping.py | The checks from SPEC.md as pytest tests, plus two for the command |
| bad.csv | Two rows: a bad number, then a good order |
| PROMPTS.md | The prompts I used, with mode and result |
| CRITIQUE.md | What Copilot got right and wrong, what I changed, and my reflection |
