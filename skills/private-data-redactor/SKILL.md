---
name: private-data-redactor
description: "Replaces emails, phone numbers, IBANs, card numbers, IP addresses, keys and chosen names in a text with labels before it is shared, and can put them back later. Use for إخفاء البيانات الشخصية قبل المشاركة."
---

# Private data redactor

`scripts/redact.py` runs on this machine and swaps private values for labels such as `[EMAIL_1]`. The same value always
gets the same label, so the text stays understandable. Python 3.9+, no packages.

## Steps

1. Ask which names, companies or addresses must go. A program cannot recognize them; the user has to list them.
2. Run `python scripts/redact.py letter.txt -o letter.safe.txt --name "Ali Hassan" --name "Acme GmbH"`.
   For many names put one per line in a file and use `--names names.txt`.
3. Read the safe version from start to end for what no pattern catches: addresses, birth dates, job titles, stories that
   point to one person. The script also counts long numbers it left in place; look at each one.
4. If the values must come back later, add `--map private-map.json`, and use `--restore private-map.json` on the answer.
   The map holds everything that was hidden: keep it on this machine and never share or commit it.

Report only the counts. Never repeat a hidden value in your answer.

## Limits

This lowers the risk; it does not make a text anonymous. It reads text files (txt, md, csv, json, logs), not Word, PDF or images.
