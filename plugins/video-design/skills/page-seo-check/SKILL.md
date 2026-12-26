---
name: page-seo-check
description: "Checks a web page's HTML, in any language, for what search engines and link previews need: title, description, headings, image texts, language, preview picture and structured data. Use before publishing a page."
---

# Page SEO check

`scripts/seo_check.py` reads one saved HTML file and works offline. Python 3.9+, no packages.

## Steps

1. Get the HTML the way a search engine sees it: the page source or the built file, not the source code of an app. If the
   source has almost no text because JavaScript fills it in, that is the first finding.
2. Run `python scripts/seo_check.py page.html`.
3. Fix `PROBLEM` lines first. For a missing title, description or image text, write a real one from the page's content, in
   the language of the page; never stuff words into it.
4. Run it again. Then name the one thing a program cannot check: whether the page answers what people search for.

Lengths are guidelines, because search engines cut texts by width and sometimes write their own. The script counts a
Chinese, Japanese or Korean sign as two letters for that reason.

If the page exists in several languages, each version needs its own address, its own title and description, and `hreflang`
links to the others.

## Limits

It does not measure speed, links from other sites or rankings, and it cannot promise a position. For several pages, also
compare titles and descriptions: every page needs its own.
