---
name: shared-expenses-settler
description: 'Settles shared costs of a trip, flat or party with the fewest transfers, exact to the last cent, in any currency. Use for "who owes whom", splitting bills, uneven shares, or a shared flat.'
---

# Shared expenses settler

`scripts/settle.py` works out who pays whom, with the fewest possible transfers. Python 3.9+, no packages.

## Steps

1. Get a table with the columns `paid_by, amount, for, note`. An Excel, OpenDocument or CSV file of the user works as it is
   when it has these column names. Turn messages, a photo or a list into a CSV. `for` lists who shares the cost:
   `Ana;Ben`, with weights `Ana:2;Ben:1`, or empty for everyone. Names can be in any script. Write amounts in full:
   30000, not 30k or 3万.
2. Show the user the table and ask about anything unclear, above all who was not part of a cost. Do not guess.
3. Run `python scripts/settle.py expenses.csv`. Add when needed:
   - `--people "Dina;Emil"` for people who share the common costs but paid nothing and stand nowhere in the table
   - `--rate TRY=0.021 --rate USD=0.92` for a trip in several currencies: put the currency of each line in a column
     `currency`. Ask the user for the rates, or look them up and say from which day they are.
   - `--decimals 0` for money without cents, such as JPY, KRW or IDR, and `--decimals 3` for KWD or TND
   - `--out result.xlsx` for a file that everyone can open
4. Check the names in the first line of the answer: nobody may be missing or stand there twice.
5. Give the list of transfers first, then the balance per person for anyone who wants to check. Money that one person already
   gave another is a line too: `paid_by` the giver, `for` the receiver.

## Limits

It asks for the rates and does not know them. The fewest-transfers promise holds up to 14 people with an open balance; the
script says so when it had to approximate.
