#!/usr/bin/env python3
"""WCAG contrast of text on a background, and the closest color that passes.

  python contrast.py "#8a8a8a" "#ffffff" [--large | --ui] [--aaa]
  python contrast.py pairs.csv                 columns: name, text, background, kind (empty, large or ui)
"""
import argparse
import csv
import io
import math
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")


def table(f):
    """Rows of a CSV file. Semicolons and tabs work too, and a short row gets empty cells."""
    text = f.read()
    return csv.DictReader(io.StringIO(text, newline=""), delimiter=max(",;\t", key=text.split("\n", 1)[0].count), restval="")


def parse(text):
    t = text.strip().lower()
    if m := re.fullmatch(r"#?([0-9a-f]{3}|[0-9a-f]{6})", t):
        h = m[1] if len(m[1]) == 6 else "".join(c * 2 for c in m[1])
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    if m := re.fullmatch(r"(?:0xff|#ff)([0-9a-f]{6})", t):
        return parse(m[1])
    if m := re.fullmatch(r"rgb\((\d{1,3})[, ]+(\d{1,3})[, ]+(\d{1,3})\)", t):
        if all(int(x) < 256 for x in m.groups()):
            return tuple(map(int, m.groups()))
    names = {"white": (255, 255, 255), "black": (0, 0, 0)}
    if t in names:
        return names[t]
    raise ValueError(f"cannot read the color {text!r}; write it like #1a2b3c")


tohex = lambda c: "#" + "".join(f"{x:02x}" for x in c)
linear = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
gamma = lambda v: 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055


def luminance(c):
    r, g, b = (linear(x / 255) for x in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    x, y = sorted((luminance(a), luminance(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def to_oklab(c):
    r, g, b = (linear(x / 255) for x in c)
    l, m, s = (math.cbrt(v) if hasattr(math, "cbrt") else v ** (1 / 3) for v in (
        0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b, 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b, 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b))
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s, 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def from_oklab(L, a, b):
    """The sRGB color, or None when a screen cannot show it."""
    l, m, s = ((L + x * a + y * b) ** 3 for x, y in ((0.3963377774, 0.2158037573), (-0.1055613458, -0.0638541728), (-0.0894841775, -1.2914855480)))
    rgb = (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s, -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)
    if any(v < -0.0005 or v > 1.0005 for v in rgb):
        return None
    return tuple(round(gamma(min(max(v, 0), 1)) * 255) for v in rgb)


def shade(color, L):
    """The same hue at another lightness, with as much of its color as a screen can show."""
    _, a, b = to_oklab(color)
    for k in range(50, -1, -1):
        if c := from_oklab(L, a * k / 50, b * k / 50):
            return c
    return (0, 0, 0) if L < 0.5 else (255, 255, 255)


def repair(move, fixed, need):
    """The closest shade of one color that reaches the ratio against the other."""
    start = to_oklab(move)[0]
    for i in range(1, 401):
        for L in (start - i / 400, start + i / 400):
            if 0 <= L <= 1 and ratio(c := shade(move, L), fixed) >= need:
                return c


def report(name, text, back, kind, aaa):
    need = {(False, False): 4.5, (True, False): 3, (False, True): 7, (True, True): 4.5}[kind in ("large", "ui"), aaa and kind != "ui"]
    r = ratio(text, back)
    shown = math.floor(r * 100) / 100
    ok = r >= need
    print(f"{'pass' if ok else 'FAIL'}  {shown:.2f} (needs {need:g})  {name + ': ' if name else ''}{tohex(text)} on {tohex(back)}")
    if not ok:
        for label, c in (("change the text to", repair(text, back, need)), ("or the background to", repair(back, text, need))):
            other = back if "text" in label else text
            if c:
                print(f"      {label} {tohex(c)} ({math.floor(ratio(c, other) * 100) / 100:.2f})")
    return ok


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("text", help="text color, or a CSV of pairs")
    p.add_argument("background", nargs="?")
    p.add_argument("--large", action="store_true")
    p.add_argument("--ui", action="store_true")
    p.add_argument("--aaa", action="store_true", help="the stricter level")
    a = p.parse_args()
    try:
        if a.background:
            ok = report("", parse(a.text), parse(a.background), "ui" if a.ui else "large" if a.large else "", a.aaa)
        else:
            with open(a.text, encoding="utf-8-sig", newline="") as f:
                rows = list(table(f))
            if not rows or not {"text", "background"} <= set(rows[0]):
                sys.exit("error: the CSV needs the columns text and background")
            results = [report(r.get("name") or "", parse(r["text"]), parse(r["background"]), (r.get("kind") or "").strip().lower(), a.aaa) for r in rows]
            print(f"\n{len(results)} pairs, {results.count(False)} fail")
            ok = all(results)
    except (ValueError, OSError) as e:
        sys.exit(f"error: {e}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    try:
        main()
    except (UnicodeDecodeError, csv.Error):
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
