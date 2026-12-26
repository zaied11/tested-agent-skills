---
name: color-contrast-fixer
description: "Measures whether text is readable on its background by the WCAG rules and finds the closest color that passes, keeping the hue. Use for websites, apps, slides, signs and brand colors, or for accessibility rules."
---

# Color contrast fixer

`scripts/contrast.py` computes the WCAG 2 contrast ratio and repairs a failing pair. Python 3.9+, no packages.

## Steps

1. One pair: `python scripts/contrast.py "#8a8a8a" "#ffffff"` (text first, then background). Add `--large` for text from 24 px,
   or from 19 px when bold, and `--ui` for icons and input borders.
2. Many pairs: a CSV with `name, text, background, kind` (kind is empty, `large` or `ui`), then
   `python scripts/contrast.py pairs.csv`. Take the colors from the CSS or theme, not from a screenshot.
3. Report failing pairs with the ratio and the suggested color. Offer both repairs, changing the text or the background, when
   a brand color must stay.
4. For text over a photo or a gradient, test the lightest and the darkest spot behind the letters.

Needed: 4.5 for normal text, 3 for large text and controls (level AA); 7 and 4.5 for level AAA. Laws in many countries ask
for level AA; `--aaa` tests the stricter one.

## Limits

A passing ratio is the minimum, not proof of good design. Scripts with fine strokes, such as Chinese, Japanese, Arabic or
Devanagari, need more than the minimum at small sizes. Do not use color alone to carry a meaning, such as red for errors.
