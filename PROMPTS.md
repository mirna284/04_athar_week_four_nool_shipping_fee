# Prompts log

Every prompt I sent for this task, in the order I sent it, with what came back
and what I did with it.

## 1 — Write the specification first

- **Mode:** Chat
- **Prompt:**
  > I have a Week 4 task: a Nool shipping fee calculator in Python. Before any code, help me write SPEC.md only. Rules: 3 zones (Cairo and Giza 50 EGP; Alexandria, Qalyubia, Sharqia, Gharbia, Dakahlia, Beheira, Monufia 65 EGP; Aswan, Luxor, Qena, Sohag, Assiut, Minya, Red Sea, Matrouh 85 EGP); names match ignoring case and surrounding spaces; weight must be above 0; the base fee covers 2 kg inclusive and each extra kg or part of a kg adds 10 EGP; an order total of 1500.00 or more ships free; errors are checked before free shipping; money is Decimal. Give me: what it does, inputs and outputs, rules, edge cases, and a numbered table of checks with input and expected output. Do not write any Python.
- **Result:** Accepted after edits. It gave me the sections and 14 checks. I added the check for 0 kg with a total of 2000.00 myself, because I wanted a row where the error and the free shipping rule disagree.

## 2 — The rules file for Copilot

- **Mode:** Chat
- **Prompt:**
  > Now write `.github/copilot-instructions.md` for this repo, 6 lines maximum: Python 3.11+, standard library only, pytest for tests, money is Decimal and never float, every file opened with encoding="utf-8", ask before changing SPEC.md or tests/.
- **Result:** Accepted as written.

## 3 — Plan the module

- **Mode:** Plan
- **Prompt:**
  > Read SPEC.md and `.github/copilot-instructions.md`. Propose a plan for shipping.py in two small steps: (1) ShippingError and shipping_fee(), (2) the command that reads a CSV and prints one line per order. Keep the module under 120 lines. Do not write or change any files yet.
- **Result:** Accepted. Two steps as asked, and it put the two error checks before the free shipping check, which is rule 8. I also asked it to list the edge cases that belong in make_data.py; it listed six and missed "0 kg with a total of 2000.00".

## 4 — Build step 1: shipping_fee()

- **Mode:** Agent (Interactive)
- **Prompt:**
  > Implement step 1 of the plan only: create shipping.py with ShippingError and shipping_fee(governorate, weight_kg, order_total) exactly as SPEC.md describes. No CSV command yet. Do not change SPEC.md or any other file. Then run: python -m pytest
- **Result:** Edited. The Decimal and the round-up were right, and the two errors came before the free shipping check. But `ceil(weight - 2)` goes negative for parcels under 2 kg, so a 0.5 kg parcel to Cairo came out at 40.00 EGP. I added the guard that keeps the extra kilos at 0. Read the whole file before running anything.

## 5 — Build step 2: the CSV command

- **Mode:** Agent (Interactive)
- **Prompt:**
  > Implement step 2 only: a function that reads the orders CSV with csv.DictReader and prints one line per order in the format SPEC.md gives, plus a main() and the `if __name__ == "__main__":` block. A row with a weight or total that is not a number must print `ORD-xxx: ERROR INVALID_NUMBER` and the run must continue. Open the file with encoding="utf-8". Do not change SPEC.md, the tests or make_data.py. Then run: python shipping.py orders.csv and python shipping.py bad.csv
- **Result:** Edited. Three problems in the first version: the file was opened without `encoding`, the `Decimal(...)` calls sat outside the try so one bad number ended the run with a traceback, and it printed only the fee without the order id. Fixed all three, then the output matched SPEC.md.

## 6 — The data generator

- **Mode:** Agent (Interactive)
- **Prompt:**
  > Create make_data.py that writes orders.csv for the calculator in SPEC.md. Columns: order_id, customer_name, governorate, weight_kg, order_total. 30 rows, made-up names in Arabic and English, `random.seed(2026)`, UTF-8, standard library only. Put these rows in on purpose: weight exactly 2.00; weight 2.01; order_total exactly 1500.00; order_total 1499.99; governorate "  gIZa  "; governorate Damietta; weight 0; weight 0 with order_total 2000.00. Do not change any other file.
- **Result:** Edited. It wrote all 30 rows and the seed was right, but ORD-001 (the 2.00 kg row) got a random total above 1500, so free shipping hid the weight rule. I set that row's total to 300.00 by hand and re-ran the script.

## 7 — The tests

- **Mode:** Agent (Interactive)
- **Prompt:**
  > Create tests/test_shipping.py with one pytest test for each of the 14 checks in SPEC.md, named after what it checks, using Decimal inputs and comparing the fee as a string so a missing ".00" fails. Add two more tests for the command: one on orders.csv that expects 30 lines and the first seven lines, and one on bad.csv that expects the error line and then `ORD-902: 50.00 EGP`. Import from the repo root.
- **Result:** Accepted. 17 tests, all passing once the module was fixed.

## 8 — Write PROMPTS.md and CRITIQUE.md

- **Mode:** Chat
- **Prompt:**
  > From this conversation, write PROMPTS.md and CRITIQUE.md for the repo. PROMPTS.md: every prompt with its mode, the prompt text and the result. CRITIQUE.md: what Copilot got right, with the evidence that proves it; what it got wrong as one table per problem (problem, code, input that showed it, expected vs got, how I found it, why it matters); a table of what I changed and how I checked it; and a short reflection. Do not invent problems I did not hit.
- **Result:** Edited. It kept every problem I actually hit, but it wrote commit hashes for a repo I had not committed yet, so I replaced that column with the file each change landed in.
