---
name: readable-colors
description: "Works out whether text is readable on its background by the WCAG rules, with a table that replaces the hard part of the formula, and finds a close color that passes. Use for websites, apps, slides, signs and brand colors, or for accessibility rules."
---

# Readable colors

"Looks fine to me" was said on a good screen, indoors, by young eyes. The contrast ratio is a number between 1 and 21, and it can be worked out.

## What is needed

| What | Level AA | Level AAA |
|---|---|---|
| normal text | 4.5 | 7 |
| large text: from 24 px, or from 19 px when bold | 3 | 4.5 |
| icons, borders of input fields, parts of charts | 3 | no rule |
| logos, and buttons that are switched off | no rule | no rule |

Laws in many countries ask for level AA, above all from public offices, and in the European Union also from many shops.

## Steps

1. Ask for the two colors as `#rrggbb`. From a style sheet or a design file, not from a photo of the screen. With an opacity, mix the color with its background
   first: part = opacity × text + (1 - opacity) × background, for each of the three parts.
2. Look up each pair of signs in the first table of `references/contrast.md`. That gives R, G and B between 0 and 1.
3. Light of a color = 0.2126 × R + 0.7152 × G + 0.0722 × B.
4. Contrast = (light of the lighter one + 0.05) ÷ (light of the darker one + 0.05). Cut it after two places, and do not round up: 4.499 fails.
5. If it fails, look for the closest color that passes. Multiply the three parts of the text color by the same number below 1 to make it darker, for example by
   0.9, and work it out again. On a dark background go the other way: part + 0.2 × (255 - part). The same table lists often used colors with their repaired
   form.
6. Offer both ways: change the text, or change the background. A brand color can stay as an area while the text on it becomes dark.
7. Give the result as a table: place, colors, contrast, needed, verdict, new color.

For text over a photo or a gradient take the worst spot behind the letters, or put a dark layer with 60% opacity between them.

## Example

Gray text `#8a8a8a` on white, normal size.

- `8a` is 0.2542 in the table, three times the same: the light is 0.2542. White has 1.
- (1 + 0.05) ÷ (0.2542 + 0.05) = 1.05 ÷ 0.3042 = **3.45**. Needed are 4.5: it fails. As large text it would pass.
- Darker: 0x8a is 138. 138 × 0.85 = 117 = `75`, in the table 0.1779. 1.05 ÷ 0.2279 = **4.60**. It passes: `#757575`.

White text on the orange `#ff8800`:

- R `ff` = 1, G `88` = 0.2462, B `00` = 0. Light = 0.2126 + 0.7152 × 0.2462 = 0.3887.
- 1.05 ÷ 0.4387 = **2.39**: it fails, also as large text.
- Two ways: keep the orange and write in black, (0.3887 + 0.05) ÷ 0.05 = 8.77. Or keep the white text on a darker orange, `#b56008`, 4.5.

## Limits

Passing is the minimum and not yet good design. Thin fonts and scripts with fine strokes, such as Chinese, Japanese, Arabic and Hindi, need more when they are
small. Do not say anything by color alone: about one man in twelve cannot tell red from green well, so an error needs a word or a sign too.
