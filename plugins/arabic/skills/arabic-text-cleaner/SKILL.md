---
name: arabic-text-cleaner
description: "Cleans Arabic text without changing words: Latin commas and question marks, spaces before punctuation, stretched letters, a detached و, broken letters copied from PDF, mixed digits. Use for تنظيف النص العربي وتصحيح علامات الترقيم."
---

# Arabic text cleaner

`scripts/clean_ar.py` corrects typing and copying faults and reports every kind of change. Python 3.9+, no packages.

## Steps

1. Run `python scripts/clean_ar.py text.txt` to see what would change, then add `-o clean.txt` to write it. A Word file stays a
   Word file with its fonts and tables: `python scripts/clean_ar.py letter.docx -o clean.docx`. It also reads PDF and web pages.
2. Choose only when the user wants it:
   - `--digits western` (123) or `--digits arabic` (١٢٣) to use one kind of digits
   - `--no-harakat` to remove vowel marks. Never do this to Quran verses, poetry or language lessons
3. Read the result once. The program corrects signs, not language: for spelling and grammar read the text yourself and show
   the user each change.

Web addresses, emails, code between backticks and numbers such as 1,250.75 are not touched. Signs such as ﷺ stay as they are,
and so does the tatweel in years like 1448هـ.

## Quran and hadith

Do not change the wording of a verse or a hadith, and do not add vowel marks from memory. Clean only the text around it, and
tell the user to compare quotations with a trusted source.
