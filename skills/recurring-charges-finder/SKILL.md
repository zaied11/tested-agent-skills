---
name: recurring-charges-finder
description: 'Finds subscriptions and other repeating charges in a bank or card statement (CSV), their yearly cost and price rises. Use for "where does my money go", forgotten subscriptions, or كشف الاشتراكات المتكررة في كشف الحساب.'
---

# Recurring charges finder

`scripts/recurring.py` reads a statement on this machine and lists what repeats every week, month, quarter or year.
Python 3.9+, no packages.

## Steps

1. Ask for a CSV export that covers at least three months; a year finds yearly charges too.
2. Run `python scripts/recurring.py statement.csv`. It finds the date, text and amount columns by itself. If it cannot,
   name them: `--date Datum --text Zweck --amount Betrag`.
3. Start with the yearly total, then the charges from the largest down. Point out price rises.
4. Ask which ones the user still wants. Never call a charge useless and never cancel anything for them.

Do not repeat account numbers, balances or unrelated transactions from the file in your answer.

## Limits

A charge needs three dates to count as weekly, monthly or quarterly, and two for yearly. The merchant's name comes from
the statement text, so two shops with nearly the same text can be merged. Rent and salaries repeat too: read before you judge.
