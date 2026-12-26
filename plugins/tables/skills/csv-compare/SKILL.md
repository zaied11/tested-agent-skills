---
name: csv-compare
description: "Shows exactly what changed between two versions of a table: new rows, removed rows and every changed cell with its old and new value. Use for price lists, stock, exports or student lists, in any language."
---

# CSV compare

`scripts/csv_compare.py` matches the rows of two files and compares every cell. It reads Excel, OpenDocument and CSV files in
any encoding, also one of each. Python 3.9+, no packages.

## Steps

1. Run `python scripts/csv_compare.py old.csv new.csv`. It finds the column that identifies a row by itself and says which
   one it took. When that is wrong, name it: `python scripts/csv_compare.py old.csv new.csv --key id`, or two columns with
   `--key name,date`.
2. Leave out noisy columns with `--ignore updated_at`. For another sheet of a workbook write `stock.xlsx#May`.
3. Summarize: how many rows are new, gone and changed, then the changes that matter. Do not read out every row.
4. For a full list add `--out changes.xlsx` (or `.csv`), with one line per changed cell.

Row order, spaces around values, `5` against `5.0`, `1.250,00 €` against `1250`, `31/12/2026` against `2026-12-31` and two
ways of storing the same accented letter do not count as changes. If the key appears twice, the script stops and names the
rows, because the comparison would be wrong.
