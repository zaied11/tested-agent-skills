---
name: csv-doctor
description: "Finds what is broken in a CSV file (encoding, separator, shifted rows, mixed dates, numbers stored as text, lost zeros) and writes a clean copy. Use when an import fails or data looks odd, or لإصلاح ملف CSV."
---

# CSV doctor

`scripts/csv_doctor.py` examines a table and can write a clean copy. Python 3.9+, no packages.

## Steps

1. Run `python scripts/csv_doctor.py data.csv`.
2. Explain the findings in the order they are printed: things that lose data first. Name the lines.
3. For a clean copy run `python scripts/csv_doctor.py data.csv --fix clean.csv`. This only does what cannot change the
   meaning: UTF-8, commas as the separator, no spaces around values, no empty rows or columns, unique column names.
4. Ask the user before anything else, such as choosing between 03/04 as March or April, or removing duplicate rows.

Never overwrite the original, and never "repair" a value by guessing.

## Reading the findings

- **shifted rows**: a separator inside a value without quotes. The clean copy keeps these rows as they are; repair them by
  hand.
- **numbers cut by Excel** (`1.23E+11`): the digits are gone. The user must export the data again with that column as text.
- **starts with = + - @**: a spreadsheet may run it as a formula. Treat files from strangers with care.
