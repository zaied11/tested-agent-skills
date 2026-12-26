---
name: shared-expenses-settler
description: 'Settles shared costs of a trip, flat or party with the fewest transfers, exact to the last cent, in any currency. Use for "who owes whom", splitting bills, uneven shares, or a shared flat.'
---

# Shared expenses settler

`scripts/settle.py` works out who pays whom, with the fewest possible transfers. Python 3.9+, no packages.

## Steps

1. Turn what the user gives you (messages, a photo, a list) into a CSV with the columns `paid_by, amount, for, note`.
   `for` lists who shares the cost: `Ana;Ben`, with weights `Ana:2;Ben:1`, or empty for everyone in the file. Names can
   be in any script. Write amounts in full: 30000, not 30k or 3万.
2. Show the user the table and ask about anything unclear, above all who was not part of a cost. Do not guess.
3. Run `python scripts/settle.py expenses.csv`. Add `--decimals 0` for money without cents, such as JPY, KRW or IDR, and
   `--decimals 3` for KWD or TND.
4. Give the list of transfers first, then the balance per person for anyone who wants to check.

## Limits

One currency per file. Convert first, and tell the user the rate you used. The fewest-transfers promise holds up to 14
people with an open balance; the script says so when it had to approximate.
