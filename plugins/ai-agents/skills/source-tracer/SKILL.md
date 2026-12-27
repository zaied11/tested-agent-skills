---
name: source-tracer
description: "Looks up every quotation, number and date of a report or AI answer in its sources and names what is missing, changed, rounded or from another context. Use before you publish, hand in or decide on a text that was written from documents."
---

# Source tracer

A fluent text can hold a figure that no source has. `scripts/trace.py` looks up each quotation, number and date in the files it came from: Word, PDF, web
pages, Excel, plain text, in any language and with any digits. Python 3.9+, no packages, no internet.

## Steps

1. Bring the sources together in one folder. Save web pages as files; a link alone cannot be checked. If you wrote the text yourself in this conversation,
   save what you really read, not your summary of it.
2. Run `python scripts/trace.py report.docx sources/`. Single files work too: `python scripts/trace.py answer.md paper.pdf table.xlsx page.html`
3. `NOT FOUND`: open the source it names and look. Correct the text, or delete the claim. Never look for a source that fits afterwards without telling the
   user that you did.
4. `CHANGED` shows the words that differ from the source. A quotation has to have the words of the source, or lose its quotation marks.
5. `LOOK`: the number exists, but somewhere else, about something else. This is how a figure of 2019 ends up in a sentence about 2026.
6. `WORKED OUT`: the number is not in the source, but follows from two others. Check the calculation and say in the text that it is one.
7. For the user: `python scripts/trace.py report.md sources/ --out checked.html` writes a page with every place marked in color. It opens on a phone.
8. Tell the user how many were looked up, how many were wrong, and what you changed.

## When you write from sources yourself

Note the file and the line beside every figure while you write, and run the check before you show the text, not only when somebody asks.

## Limits

It checks figures and words, not whether the source is right, or whether the sentence draws the right conclusion. In a test with 534 numbers changed on
purpose it named 95%; the rest were changed to a number that also stands beside the right one. Small numbers such as "3 reasons" are left out. A scanned PDF
without text has to go through text recognition first.
