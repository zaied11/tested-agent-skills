#!/usr/bin/env python3
"""Build a readable color scale from one brand color.

  python palette.py "#0f766e"
  python palette.py "#0f766e" --css --name teal       (or --flutter, --json)
"""
import argparse
import json
import math
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
STEPS = {50: 0.975, 100: 0.945, 200: 0.895, 300: 0.825, 400: 0.735, 500: 0.645, 600: 0.555, 700: 0.475, 800: 0.395, 900: 0.325, 950: 0.245}
tohex = lambda c: "#" + "".join(f"{x:02x}" for x in c)
linear = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
gamma = lambda v: 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055


def luminance(c):
    r, g, b = (linear(x / 255) for x in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    x, y = sorted((luminance(a), luminance(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def to_lch(c):
    r, g, b = (linear(x / 255) for x in c)
    l, m, s = (v ** (1 / 3) for v in (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b, 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b,
                                      0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b))
    a, b = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s, 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, math.hypot(a, b), math.atan2(b, a)


def color(L, C, H):
    """The sRGB color; its strength is lowered until a screen can show it."""
    for k in range(100, -1, -1):
        a, b = C * k / 100 * math.cos(H), C * k / 100 * math.sin(H)
        l, m, s = ((L + x * a + y * b) ** 3 for x, y in ((0.3963377774, 0.2158037573), (-0.1055613458, -0.0638541728), (-0.0894841775, -1.2914855480)))
        rgb = (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
               -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)
        if all(-0.0005 <= v <= 1.0005 for v in rgb):
            return tuple(round(gamma(min(max(v, 0), 1)) * 255) for v in rgb)
    return (255, 255, 255) if L > 0.5 else (0, 0, 0)


def scale(brand):
    L, C, H = to_lch(brand)
    home = min(STEPS, key=lambda s: abs(STEPS[s] - L))
    out = {}
    for s, target in STEPS.items():
        far = abs(target - L)
        strength = max(1 - 1.25 * max(far - 0.12, 0), 0.25) * (0.55 if target > 0.93 else 0.8 if target > 0.88 else 1)
        out[s] = brand if s == home else color(target, C * strength, H)
    return out, home


def roles(steps, home):
    """Steps for each job, chosen by measured contrast."""
    white, night = (255, 255, 255), (17, 20, 24)
    first = lambda order, *against: next(s for s in order if all(ratio(steps[s], x) >= 4.5 for x in against))
    order = sorted(steps)
    dark_enough = [s for s in order if s >= home] + [s for s in reversed(order) if s < home]
    light_enough = sorted((s for s in order), key=lambda s: (abs(s - 300), s))
    main, link = first(dark_enough, white), first(order, white, steps[50])
    soft_text = first([s for s in order if s >= 700] + [950], steps[100])
    d_main = first(light_enough, night, steps[950])
    d_soft_text = first([200, 100, 50], steps[900])
    return {
        "light": {"primary": steps[main], "on-primary": white, "soft": steps[100], "on-soft": steps[soft_text], "link": steps[link], "background": white},
        "dark": {"primary": steps[d_main], "on-primary": steps[950], "soft": steps[900], "on-soft": steps[d_soft_text], "link": steps[d_main], "background": night},
    }


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("color")
    p.add_argument("--name", default="brand")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--css", action="store_true")
    g.add_argument("--flutter", action="store_true")
    g.add_argument("--json", action="store_true")
    a = p.parse_args()
    m = re.fullmatch(r"#?([0-9a-fA-F]{6}|[0-9a-fA-F]{3})", a.color.strip())
    if not m or not re.fullmatch(r"[a-z][a-z0-9-]*", a.name):
        sys.exit("error: write the color like #0f766e, and the name in small letters")
    h = m[1] if len(m[1]) == 6 else "".join(c * 2 for c in m[1])
    brand = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    steps, home = scale(brand)
    themes = roles(steps, home)
    if a.json:
        print(json.dumps({a.name: {str(s): tohex(c) for s, c in steps.items()}, **{t: {k: tohex(c) for k, c in r.items()} for t, r in themes.items()}}, indent=2))
    elif a.css:
        print(":root {\n" + "\n".join(f"  --{a.name}-{s}: {tohex(c)};" for s, c in steps.items()))
        print("\n".join(f"  --{k}: {tohex(c)};" for k, c in themes["light"].items()) + "\n}")
        print("@media (prefers-color-scheme: dark) {\n  :root {\n" + "\n".join(f"    --{k}: {tohex(c)};" for k, c in themes["dark"].items()) + "\n  }\n}")
    elif a.flutter:
        dart = lambda c: f"Color(0xFF{tohex(c)[1:].upper()})"
        camel = lambda k: re.sub(r"-(\w)", lambda x: x[1].upper(), k)
        print("import 'package:flutter/material.dart';\n")
        print(f"const {camel(a.name)} = MaterialColor(0xFF{tohex(steps[500])[1:].upper()}, {{\n" + "\n".join(f"  {s}: {dart(c)}," for s, c in steps.items()) + "\n});\n")
        for t, r in themes.items():
            print(f"abstract final class {t.title()}Colors {{\n" + "\n".join(f"  static const {camel(k)} = {dart(c)};" for k, c in r.items()) + "\n}\n")
    else:
        print("step | color | on white | on black")
        for s, c in steps.items():
            print(f"{s} | {tohex(c)} | {ratio(c, (255, 255, 255)):.1f} | {ratio(c, (0, 0, 0)):.1f}" + ("   <- the brand color" if s == home else ""))
        for t, r in themes.items():
            print(f"\n{t} theme")
            for k, c, back in (("primary", r["primary"], None), ("on-primary", r["on-primary"], r["primary"]), ("soft", r["soft"], None), ("on-soft", r["on-soft"], r["soft"]),
                               ("link", r["link"], r["background"])):
                print(f"  {k:10} {tohex(c)}" + (f"   contrast {math.floor(ratio(c, back) * 10) / 10}" if back else ""))


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
