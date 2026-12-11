# Copilot instructions for this repo
- Python 3.11+, standard library only. `pytest` is allowed, for the tests only.
- Run the command: `python shipping.py orders.csv`. Run the tests: `python -m pytest`.
- Money is `decimal.Decimal` with 2 decimals. Never `float`.
- Every file is opened with `encoding="utf-8"`.
- Ask me before you change `SPEC.md` or anything under `tests/`.
