---
name: list-matcher
description: "Brings two lists together even when names are written differently: who is on both, who is missing, who has not paid, with sums from a bank statement. Use for members and payments, guests and answers, customers or stock lists."
---

# List matcher

`scripts/match_lists.py` pairs the rows of two tables (Excel, OpenDocument or CSV). Capitals, accents, titles, the order of the
words and phone prefixes do not matter, and typing mistakes are found. Python 3.9+, no packages.

## Steps

1. Ask which column both lists share. A number that is the same in both, such as an email, phone or customer number, is better
   than a name.
2. Run one of these:
   - `python scripts/match_lists.py members.csv guests.csv --on name`; with different column names `--on name=customer`, with
     two columns `--on "first name+last name=name"`
   - against a bank statement, where the name stands somewhere in a longer text:
     `python scripts/match_lists.py members.csv statement.csv --on name=text --inside --sum amount --owed fee --out result.xlsx`.
     It adds up what everybody paid and shows what is still open.
3. Go through **likely** pairs with the user, one by one. They are guesses from the spelling: father and son can have nearly
   the same name. Fix the spelling in a copy of the list, or raise `--likely 0.92` when too many are wrong.
4. Look at **fits several rows** and **only in the second list** too: a payment under another name hides there.
5. Report who is missing or has not paid only after that, and say which pairs a person confirmed.

`--out result.xlsx` keeps the first list as it is and adds the columns `found`, the text it was paired with, and the sums.

## Limits

It compares letters, not people. It does not know that Bill is William, or that 王 and Wang are the same. Every row of the
second list goes to one row of the first. For two versions of the same table use csv-compare.
