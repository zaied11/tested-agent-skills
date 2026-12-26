---
name: private-data-redactor
description: "Replaces emails, phone numbers, bank and card numbers, ID numbers, keys and chosen names in a text with labels before it is shared, in any language and script, and can put them back later. Use to make a text safe to share."
---

# Private data redactor

`scripts/redact.py` runs on this machine and swaps private values for labels such as `[EMAIL_1]`. The same value always
gets the same label, so the text stays understandable. Python 3.9+, no packages.

## Steps

1. Ask which names, companies or addresses must go. A program cannot recognize them; the user has to list them.
2. Run `python scripts/redact.py letter.txt -o letter.safe.txt --name "Ana Silva" --name "Acme GmbH" --name 王小明`.
   For many names put one per line in a file and use `--names names.txt`. In languages where names change their ending,
   such as Russian, Polish or Finnish, list each form that occurs. `--dates` hides dates too, such as dates of birth.
   - Word: `python scripts/redact.py contract.docx -o contract.safe.docx --names names.txt` keeps the form and also cleans
     headers, comments, tracked changes, links, authors and properties. Pictures stay: look at logos and signatures.
   - Tables (Excel, OpenDocument, CSV): `python scripts/redact.py customers.csv -o customers.safe.xlsx --column name` hides
     a whole column; repeat it for more. The new file holds only the values of one sheet.
   - PDF, OpenDocument text and e-books come out as text.
3. Read the safe version from start to end for what no pattern catches: addresses, birth dates, job titles, stories that
   point to one person. Look at every line the script names with "check": numbers it left, and parts of names.
4. If the values must come back later, add `--map private-map.json`, and use `--restore private-map.json` on the answer.
   The map holds everything that was hidden: keep it on this machine and never share or commit it.

Report only the counts. Never repeat a hidden value in your answer.

Phone numbers of all countries are found when they start with + or look like a phone number. Personal numbers of Brazil,
China, France, Germany, India, Italy, Korea, Mexico, Spain, the United Kingdom and the USA are known by their form; any
other number with nine or more digits is hidden as `[NUMBER_1]`.

## Limits

This lowers the risk; it does not make a text anonymous. Short numbers can stay, such as an 8-digit phone number written
like an amount; the script names the lines with six or more digits in a row. It cannot black out a PDF or a picture: text
under a black box can often still be copied, so make a new file from the safe version.
