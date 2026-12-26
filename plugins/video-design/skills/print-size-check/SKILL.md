---
name: print-size-check
description: "Tells whether a picture is sharp enough for a print size such as A4, Letter, 10x15 cm, 4x6 inches or a poster, how much gets cropped, and the largest good size. Use before ordering prints, flyers, cards or photo books."
---

# Print size check

`scripts/print_size.py` reads the real size of a picture and compares it with the paper. Python 3.9+, no packages.

## Steps

1. Run `python scripts/print_size.py photo.jpg --size a4`, or `--size 10x15cm`, `--size 8x10in`, `--size letter`. Always write
   the unit: 4x6 means inches in the USA and India and nothing elsewhere. Without `--size` it lists the largest good sizes.
   For print shops that cut the edge add `--bleed 3mm`.
2. Give the verdict in plain words, then what is cropped. If more than 5% goes, ask what matters at the edges of the picture.
3. If the picture is too small, suggest a smaller print or the original file: pictures that came through a messenger or a
   web page are often shrunk. Enlarging with software adds pixels, not detail.

It knows A and B sizes, the Japanese B sizes, US sizes, Japanese photo sizes (L, 2L, KG) and business cards by name; `--help`
lists them. A visa or passport photo is given by its measures, such as `--size 35x45mm` or `--size 2x2in`: look up what the
country asks for.

Rule of thumb in the script: 300 pixels per inch for things held in the hand, 200 is still good, 150 is enough for a poster
seen from more than a meter away.

## Limits

It reads JPEG, PNG, GIF and WebP. It measures pixels, not blur, noise or color: look at the picture at full size too.
