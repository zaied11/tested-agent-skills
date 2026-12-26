#!/usr/bin/env python3
"""Scale the amounts of a recipe.

  python scale.py recipe.txt --servings 4 10
  python scale.py recipe.txt --pan 20 26          round pans, by diameter; 20x30 is a rectangle
  python scale.py recipe.txt --factor 0.5
"""
import argparse
import math
import re
import sys
from fractions import Fraction

sys.stdout.reconfigure(encoding="utf-8")
GLYPH = {"½": "1/2", "⅓": "1/3", "⅔": "2/3", "¼": "1/4", "¾": "3/4", "⅛": "1/8", "⅜": "3/8", "⅝": "5/8", "⅞": "7/8"}
SHOW = {Fraction(v): k for k, v in GLYPH.items()}
WORDS = {"نصف": "1/2", "ربع": "1/4", "ثلث": "1/3", "half": "1/2", "quarter": "1/4"}
SPOONS = {"cup", "cups", "tbsp", "tsp", "tablespoon", "tablespoons", "teaspoon", "teaspoons", "كوب", "أكواب", "اكواب", "كوبان",
          "ملعقة", "ملاعق", "معلقة", "فنجان"}
SMALL = {"g", "gr", "gram", "grams", "ml", "mg", "غرام", "غم", "جرام", "غ", "مل"}
LARGE = {"kg", "l", "lb", "lbs", "oz", "liter", "litre", "liters", "litres", "cl", "dl", "كيلو", "كغ", "كغم", "لتر"}
CAREFUL = r"\b(salt|baking (?:powder|soda)|yeast|pepper|chil[il]i?|cayenne|clove|nutmeg|gelatin\w*)\b|ملح|خميرة|بيكن[جغ]|بيكربونات|فلفل|بهارات|هيل|قرنفل|جيلاتين"
NUM = r"\d+\s+\d+/\d+|\d+/\d+|\d+(?:[.,]\d+)?"
LINE = re.compile(rf"^(\s*(?:[-*•]\s*)?)({NUM})(?:\s*(?:-|–|to|إلى)\s*({NUM}))?(\s*)([^\W\d_]*)(.*)$", re.S)


def clean(line):
    line = line.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩٫", "0123456789."))
    for k, v in GLYPH.items():
        line = re.sub(rf"(\d)?\s*{k}", lambda m: f"{m[1]} {v}" if m[1] else v, line)
    return re.sub(r"^(\s*(?:[-*•]\s*)?)(" + "|".join(WORDS) + r")\s", lambda m: f"{m[1]}{WORDS[m[2]]} ", line)


def value(text):
    return sum(Fraction(x.replace(",", ".")) for x in text.split())


def nice(v, unit):
    """The amount as a cook would write it, and whether rounding changed it by more than 5%."""
    if unit in SMALL:
        step = 5 if v >= 100 else 1 if v >= 10 else Fraction(1, 2)
        r = max(round(v / step) * step, Fraction(1, 2))
        text = f"{float(r):g}"
    elif unit in LARGE:
        r = Fraction(round(v * 100), 100)
        text = f"{float(r):g}"
    else:
        parts = [Fraction(0), Fraction(1), *SHOW] if unit in SPOONS else [Fraction(0), Fraction(1, 2), Fraction(1)]
        whole = v.numerator // v.denominator
        r = whole + min(parts, key=lambda x: abs(v - whole - x))
        r = r or min(p for p in parts if p)
        whole, rest = divmod(r, 1)
        text = f"{whole or ''}{SHOW.get(rest, '')}"
    return text, abs(r - v) > v / 20


def area(pan):
    sides = [float(x) for x in re.split(r"[x×*]", pan.lower())]
    return math.pi * sides[0] ** 2 / 4 if len(sides) == 1 else sides[0] * sides[1]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--servings", nargs=2, metavar=("FROM", "TO"))
    g.add_argument("--pan", nargs=2, metavar=("FROM", "TO"))
    g.add_argument("--factor")
    a = p.parse_args()
    try:
        factor = (Fraction(a.servings[1]) / Fraction(a.servings[0]) if a.servings else Fraction(a.factor) if a.factor
                  else Fraction(area(a.pan[1]) / area(a.pan[0])).limit_denominator(1000))
        assert factor > 0
    except (ValueError, ZeroDivisionError, AssertionError):
        sys.exit("error: the sizes must be numbers above zero")
    print(f"times {float(factor):.2f}\n")
    careful, rounded, plain = [], [], []
    for line in open(a.file, encoding="utf-8-sig").read().splitlines():
        m = LINE.match(clean(line))
        if not m:
            print(line)
            if line.strip():
                plain.append(line.strip())
            continue
        lead, low, high, space, unit, rest = m.groups()
        texts = [nice(value(x) * factor, unit.lower()) for x in (low, high) if x]
        print(f"{lead}{'-'.join(t for t, _ in texts)}{space}{unit}{rest}")
        name = f"{unit}{rest}".strip()
        if any(off for _, off in texts):
            rounded.append(f"{name}: exactly {float(value(low) * factor):.2f}")
        if re.search(CAREFUL, name, re.I) and not Fraction(2, 3) <= factor <= Fraction(3, 2):
            careful.append(name)
    for title, items in (("start lower and adjust to taste or rise", careful), ("rounded by more than 5%", rounded),
                         ("no amount found, kept as written", plain)):
        if items:
            print(f"\n{title}:")
            for x in items:
                print(f"  {x}")


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
