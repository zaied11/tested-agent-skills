---
name: citation-checker
description: "Compares the citations in a paper with its reference list, in about 40 languages, and finds sources that are missing, unused or have another year, in author-year and numbered styles. Use before submitting a thesis or article."
---

# Citation checker

`scripts/check_citations.py` reads a Word, OpenDocument, PDF, Markdown or text file. Python 3.9+, no packages.

## Steps

1. Run `python scripts/check_citations.py paper.docx`. The style is recognized by itself: `(Smith, 2020)`, `(王，2020)`
   or `[3]`. So is the heading of the list: References, Bibliografía, Literatur, Список литературы, 参考文献, المراجع and others.
2. Go through the findings with the user:
   - **cited, not in the list**: add the source or remove the claim
   - **in the list, never cited**: remove it, or cite it where it was used
   - **different year**: check the source itself; do not guess which year is right
3. Never invent a missing reference, a DOI or a page number. If you look up a source, check that the title and the authors
   match what the text claims.

Years of the Buddhist, Hijri and Iranian calendars are compared as they are written.

## Limits

It compares names and years. It cannot tell whether a source supports the sentence. Footnotes in Word are read too, but only
citations in brackets are found there, so a paper that writes its sources out in footnotes cannot be checked. An author
cited in one script and listed in another (Мураками and Murakami) counts as missing. Read each finding before you act on it.
