---
name: mail-merge
description: "Fills a Word letter, contract, certificate or text for every row of a table and keeps the fonts and the form, as one file each or one file to print. Use for letters to many people, certificates, contracts or personal emails."
---

# Mail merge

`scripts/merge.py` puts the values of a table (Excel, OpenDocument or CSV) into a template, row by row. Nothing is retyped, so
no name gets lost or mixed up. Python 3.9+, no packages.

## Steps

1. Take the user's Word file as the template, or write the text with them. Put the names of the columns in braces where the
   values belong: `Dear {name}`, `{street}`, `{city}`. `«name»` works too.
   - `{date|31.12.2026}` or `{date|12/31/2026}` writes dates in that form, `{amount|1.234,50}` or `{amount|1,234.50 $}` numbers.
   - A line that holds only an empty place, such as a second address line, is left out by itself.
2. Look first: `python scripts/merge.py letter.docx people.csv --check`. It shows the first letter, the empty cells and any
   place without a column. Fix the table or ask the user; do not fill gaps yourself.
3. Then make them:
   - `python scripts/merge.py letter.docx people.csv -o letters --file "Letter {name}"` writes one Word file for each row
   - `python scripts/merge.py letter.docx people.csv -o all.docx` writes one file to print, a new page for each row
   - `python scripts/merge.py mail.txt people.csv -o mails.xlsx` fills a text and saves it as a column of the table, for emails
4. Open two or three results, best the longest name and one with an empty cell, and compare them with the table. Give the
   user the number of letters and the lines you asked about.

For words that depend on the person, such as Mr and Ms, add a column `greeting` to the table and let the user check it.

## Limits

It sends nothing. A place in the header or footer works for separate files, not for one file with all letters. Pictures and
links stay the same in every copy. The template must be `.docx`; save older files or OpenDocument in that form first.
