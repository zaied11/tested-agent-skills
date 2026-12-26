---
name: brand-palette-maker
description: "Builds a full, readable color scale from one brand color, with light and dark theme roles, as CSS variables, Flutter code or JSON. Use when starting a website, app, shop or slides, or when text on a brand color is hard to read."
---

# Brand palette maker

`scripts/palette.py` makes eleven even steps from one color and picks roles that are readable by calculation, not by eye.
Python 3.9+, no packages.

## Steps

1. Ask for the brand color. If there is only a logo, ask the user which color in it is the main one.
2. Run `python scripts/palette.py "#0f766e"`. Add `--css`, `--flutter` or `--json` for code, and `--name teal` for the names.
3. Use the **roles** (`primary`, `on-primary`, `soft`, `on-soft`, `link`), not the raw steps. Their contrast is printed next to
   them and always reaches 4.5.
4. The brand color itself stays unchanged in the scale. If it is too light for white text, the primary role uses a darker
   step; explain that this is on purpose, and keep the exact brand color for the logo and large areas.
5. Keep red, amber and green for errors, warnings and success. If the brand color is one of these, choose another shape or an
   icon for such messages as well.

Colors mean different things in different places: red is a warning in one market and good luck, or a rising share price, in
another. If the product is for several countries, mention it.

## Limits

One color family. For a second brand color run it again; use at most two in one design.
