---
name: spending-summary
description: 'Adds up a bank or card statement of any country by category and month, exactly and without losing a line, and compares it with a budget. Use for "where does my money go", a household budget, or money before a big decision.'
---

# Spending summary

You know which shop sells what; `scripts/spending.py` adds up without mistakes. The statement stays on this machine.
Python 3.9+, no packages.

## Steps

1. Ask for an export of the account (CSV, Excel or OpenDocument), best of three months or more. Several files go in together,
   also when they overlap: `january.csv february.csv`.
2. Run `python scripts/spending.py statement.csv`. Compare the first lines with the statement: how one date and one amount
   were read, and the total. It lists the shops and people with their sums.
3. Write `rules.txt` with one line for each category, the special before the general:

   ```
   netflix, spotify = Subscriptions
   lidl, aldi, carrefour = Food
   shell, bus, metro = Transport
   savings account = -
   ```

   `-` leaves out money that only moves between the user's own accounts. Use 6 to 12 categories in the user's language. Ask
   about names you do not know instead of guessing.
4. Run `python scripts/spending.py statement.csv --rules rules.txt --out summary.xlsx --items items.xlsx` and add rules until
   little is left under "not sorted yet".
5. Report the biggest categories, what a normal month costs, and the largest changes. For limits add
   `--budget "Food=400, Fun=100"`. Do not judge how the user lives; say what the numbers show.

Do not repeat account numbers or names of private people in your answer. Keep `rules.txt`: next month only new shops are left.

## Limits

Cash, and shops that sell everything, cannot be split. A refund counts as money that came in. It is a summary, not
financial advice. It was tried on made-up statements in the formats of 49 countries, not on a real one of every bank.
