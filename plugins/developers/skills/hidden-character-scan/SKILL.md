---
name: hidden-character-scan
description: "Finds invisible and look-alike characters in code and text: direction controls, zero-width characters, odd spaces, letters of another alphabet inside a word. Use for strange bugs, code from strangers, or copied passwords."
---

# Hidden character scan

Two texts can look the same and still differ, and code can show something other than what it runs. `scripts/scan_hidden.py`
names every such character with its line and column. Python 3.9+, no packages.

## Steps

1. Run `python scripts/scan_hidden.py FILE_OR_FOLDER`.
2. Read the findings in this order:
   - **DANGER**: characters that reorder text on screen (the "Trojan Source" trick) or letters from another alphabet inside a
     word. In code from a stranger, do not run it before this is explained.
   - **odd**: zero-width characters, unusual spaces and stray byte-order marks. They break comparisons, searches, passwords
     and `if` conditions without any visible reason.
3. To clean a text: `python scripts/scan_hidden.py file.txt --clean clean.txt`. It removes or replaces the **odd** ones and
   leaves the DANGER ones for a person. Word files work the same way and keep their form: `letter.docx --clean clean.docx`.

Characters that belong there are left alone: joiners inside emoji and in Persian, Urdu and Indian scripts, breaks between
Thai or Khmer words, the wide space of Japanese and Chinese, the fixed space of French, and direction marks next to Arabic or
Hebrew letters.
