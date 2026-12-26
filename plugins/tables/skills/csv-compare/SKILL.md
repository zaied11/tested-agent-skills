---
name: csv-compare
description: "Shows exactly what changed between two versions of a table: new rows, removed rows and every changed cell with its old and new value. Use for price lists, stock, exports or student lists, in any language."
---

# CSV compare

`scripts/csv_compare.py` matches rows by a key and compares every cell. Python 3.9+, no packages.

## Steps

1. Find the column that identifies a row, such as an ID, SKU or email. If one column is not enough, join two:
   `--key name,date`.
2. Run `python scripts/csv_compare.py old.csv new.csv --key id`. Leave out noisy columns with `--ignore updated_at`.
3. Summarize: how many rows are new, gone and changed, then the changes that matter. Do not read out every row.
4. For a full list add `--out changes.csv`, with one line per changed cell.

Row order, spaces around values, `5` against `5.0` or `7,0` against `7,00`, and two ways of storing the same accented
letter do not count as changes. If the key appears twice, the script stops and names the rows, because the comparison would
be wrong.

If letters come out wrong, make a UTF-8 copy of both files first; the csv-doctor skill does that.
