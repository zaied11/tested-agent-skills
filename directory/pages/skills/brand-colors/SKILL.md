---
name: brand-colors
description: "Makes a full set of readable colors out of one brand color: button, text on it, soft areas and links, for a light and a dark page, from ready scales in 13 colors. Use when a website, app, shop or slides begin, or when text on a brand color is hard to read."
---

# Brand colors

One color is a logo. A page needs about ten: for buttons, for the text on them, for soft areas, for links, and all of that again in the dark.

## Steps

1. Ask for the brand color as `#rrggbb`. If there is only a logo, ask which of its colors is the main one.
2. Find its hue: the first number of the color in HSL, which every color picker shows. By hand: the largest of the three parts says where it lies. Red largest:
   60 × (G - B) ÷ (largest - smallest). Green largest: the same with (B - R), plus 120. Blue largest: with (R - G), plus 240. Below zero add 360.
3. Take the row with the nearest hue in `references/scales.md`. It has eleven steps from light to dark and the roles for both pages, each with its contrast.
4. Decide where the brand color itself goes. How readable is white text on it? The skill `readable-colors` of this plugin shows how to work that out.
   - 4.5 or more: it is the color of the main button, in place of `primary` in the table.
   - less: the button takes `primary` of the table, which is darker. The brand color stays for the logo, for large areas and for pictures. Say that this is on
     purpose.
   - a very light brand color, such as yellow: a button in the brand color with dark text is fine as well. Take step 950 for the text.
5. Give the user a small table with the roles, and the code if it is wanted: CSS variables, Flutter or JSON.
6. Grays: take a real gray or one with a touch of the hue. Text in pure black is hard on the eyes; `#1f2328` is enough.
7. Keep red, amber and green for error, warning and success. If the brand itself is red, errors need a symbol and a word as well.

A quiet brand color, such as an old pink, looks wrong beside these vivid steps. Then mix each step with a third of gray of the same lightness, and work out the
contrast again.

## Example

A shop with the color `#0f766e`.

- Parts: 15, 118, 110. Green is the largest: 60 × (110 - 15) ÷ (118 - 15) + 120 = 175. The nearest row is **teal** with 172.
- White on `#0f766e` has a contrast of 5.4, so the brand color can be the button.

| Role | Light page | Dark page |
|---|---|---|
| button | `#0f766e` | `#4ce1c9` |
| text on the button | `#ffffff` | `#002721` |
| soft area, such as a hint | `#c0fbee` | `#003e35` |
| text on the soft area | `#006c5e` | `#90f2df` |
| link | `#0f766e` | `#4ce1c9` |
| page | `#ffffff` | `#111418` |

```css
:root { --button: #0f766e; --on-button: #ffffff; --soft: #c0fbee; --on-soft: #006c5e; --link: #0f766e; --page: #ffffff; }
@media (prefers-color-scheme: dark) {
  :root { --button: #4ce1c9; --on-button: #002721; --soft: #003e35; --on-soft: #90f2df; --link: #4ce1c9; --page: #111418; }
}
```

## Limits

At most two brand colors in one design. Colors do not mean the same everywhere: red is a loss at the stock exchange in Europe and a gain in China, and white is
the color of weddings in some countries and of mourning in others. For several countries, ask somebody who lives there.
