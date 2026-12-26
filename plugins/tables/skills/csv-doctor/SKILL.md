---
name: csv-doctor
description: "Finds what is broken in a CSV or Excel table from any country (old encodings, separator, shifted rows, mixed dates, numbers stored as text, lost zeros) and writes a clean copy. Use when an import fails or letters and numbers look odd."
---

# CSV doctor

`scripts/csv_doctor.py` examines a table (CSV, Excel or OpenDocument) and can write a clean copy. Python 3.9+, no packages.

## Steps

1. Run `python scripts/csv_doctor.py data.csv`.
2. If the file is not UTF-8, the script says which encoding it chose and shows the same words in other readings. Ask the
   user which line shows real words, and add `--encoding` with the name beside it when it is another one.
3. Explain the findings in the order they are printed: things that lose data first. Name the lines.
4. For a clean copy run `python scripts/csv_doctor.py data.csv --fix clean.csv`. This only does what cannot change the
   meaning: UTF-8, commas as the separator, no spaces around values, no empty rows or columns, unique column names, no
   title lines above the table. With `--fix clean.xlsx` it writes an Excel file.
5. Offer the rest, and add only what the user wants:
   - `--plain-dates` writes every date as 2026-12-31. When 03/04 can be April or March, the script stops: ask, then add
     `--day-first` or `--month-first`.
   - `--plain-numbers` writes 1.250,50 € as 1250.50. Codes that start with 0 stay text.
   - `--drop-copies` keeps one of several rows that are exactly the same. Show the number first; two equal sales can be real.

Never overwrite the original, and never "repair" a value by guessing.

## Reading the findings

- **shifted rows**: a separator inside a value without quotes. The clean copy keeps these rows as they are; repair them by
  hand.
- **numbers cut by Excel** (`1.23E+11`): the digits are gone. The user must export the data again with that column as text.
- **starts with = + - @**: a spreadsheet may run it as a formula. Treat files from strangers with care.

## Limits

Old encodings of Arabic, Chinese, Cyrillic, Greek, Hebrew, Japanese, Korean, Thai, Turkish, Vietnamese and of Central and
Western Europe are recognized by their letters. With only a few words in the file the guess can be wrong, so always show it.
