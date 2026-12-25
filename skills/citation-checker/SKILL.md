---
name: citation-checker
description: "Compares the citations in a paper with its reference list and finds sources that are missing, unused or have a different year, in author-year and numbered styles. Use before submitting, or لمطابقة المراجع مع المتن."
---

# Citation checker

`scripts/check_citations.py` reads a Word, Markdown or text file. Python 3.9+, no packages.

## Steps

1. Run `python scripts/check_citations.py paper.docx`. The style is recognized by itself: `(Smith, 2020)` or `[3]`.
2. Go through the findings with the user:
   - **cited, not in the list**: add the source or remove the claim
   - **in the list, never cited**: remove it, or cite it where it was used
   - **different year**: check the source itself; do not guess which year is right
3. Never invent a missing reference, a DOI or a page number. If you look up a source, check that the title and the authors
   match what the text claims.

## Limits

It compares names and years. It cannot tell whether a source supports the sentence. Footnotes in Word are not read.
Unusual styles can give false alarms, so read each finding before you act on it.
