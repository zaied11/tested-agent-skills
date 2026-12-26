---
name: recurring-charges-finder
description: 'Finds subscriptions and other repeating charges in a bank or card statement (CSV, Excel) of any country, their yearly cost and price rises. Use for "where does my money go", forgotten subscriptions, or before cancelling.'
---

# Recurring charges finder

`scripts/recurring.py` reads a statement on this machine and lists what repeats every week, month, quarter or year.
Python 3.9+, no packages.

## Steps

1. Ask for an export of the account (CSV, Excel or OpenDocument) that covers at least three months; a year finds yearly
   charges too. Several files, such as one for each month, go in together: `january.csv february.csv march.csv`. From a PDF
   take the lines out into a CSV first and compare their number and sum with the PDF.
2. Run `python scripts/recurring.py statement.csv`. It finds the date, text and amount columns by itself in about 35
   languages, also when debits have a column of their own. If it cannot, name them:
   `--date Datum --text Zweck --amount Betrag`.
3. Look at the first line of the answer. It shows how one date and one amount were read. If that is wrong, add
   `--month-first` for 12/31/2027, `--decimal ","` for 1.234,56, or `--encoding cp1251` when letters come out wrong.
   `--out subscriptions.xlsx` saves the list.
4. Start with the yearly total, then the charges from the largest down. Point out price rises.
5. Ask which ones the user still wants. Never call a charge useless and never cancel anything for them.

Do not repeat account numbers, balances or unrelated transactions from the file in your answer.

## Limits

A charge needs three dates to count as weekly, monthly or quarterly, and two for yearly. The merchant's name comes from
the statement text, so two shops with nearly the same text can be merged. Rent repeats too: read before you judge. It was
tried on made-up statements in the formats of 49 countries, not on a real one of every bank.
