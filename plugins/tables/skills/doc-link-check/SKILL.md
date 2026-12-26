---
name: doc-link-check
description: "Finds broken links, headings and images inside a folder of Markdown files in any language, including upper and lower case mistakes that only show on GitHub. Use before publishing docs, a wiki or a README."
---

# Doc link check

`scripts/check_links.py` checks every link that points inside the project. It works offline. Python 3.9+, no packages.

## Steps

1. Run `python scripts/check_links.py .` in the project folder, or name one folder or file.
2. Repair each finding at its source. When a file was moved, change the link; when a heading was renamed, use the new
   anchor the script suggests.
3. Run it again until it reports nothing.

It checks relative links and images, `#anchors` in the same or another file (headings in every script), and reference links
such as `[text][name]` without a definition. Wrong upper or lower case is reported too: it works on Windows and macOS and
breaks on GitHub.

In translated docs each language has its own headings, so its links need its own anchors.

## Limits

Web addresses are counted, not opened. Anchors follow GitHub's rules; other sites may build them differently. Links inside
code blocks are ignored on purpose.
