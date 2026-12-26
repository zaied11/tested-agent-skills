#!/usr/bin/env python3
"""WCAG contrast of text on a background, and the closest color that passes.

  python contrast.py "#8a8a8a" "#ffffff" [--large | --ui] [--aaa]
  python contrast.py style.css                 every rule of a style sheet or of the styles in a web page, light and dark
  python contrast.py pairs.csv                 columns: name, text, background, kind (empty, large or ui); Excel files work too

Colors: #1a2b3c, rgb(26 43 60 / 80%), hsl(210 40% 98%), oklch(62% 0.19 259), names such as navy. In #RRGGBBAA the last two digits are the opacity, as in CSS;
write Android's and Flutter's AARRGGBB as 0xFF1A2B3C.
"""
import argparse
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from files import fields

NAMES = dict(x.split(":") for x in """aliceblue:f0f8ff antiquewhite:faebd7 aqua:00ffff aquamarine:7fffd4 azure:f0ffff beige:f5f5dc bisque:ffe4c4 black:000000 blanchedalmond:ffebcd blue:0000ff blueviolet:8a2be2 brown:a52a2a burlywood:deb887
cadetblue:5f9ea0 chartreuse:7fff00 chocolate:d2691e coral:ff7f50 cornflowerblue:6495ed cornsilk:fff8dc crimson:dc143c cyan:00ffff darkblue:00008b darkcyan:008b8b darkgoldenrod:b8860b darkgray:a9a9a9
darkgreen:006400 darkgrey:a9a9a9 darkkhaki:bdb76b darkmagenta:8b008b darkolivegreen:556b2f darkorange:ff8c00 darkorchid:9932cc darkred:8b0000 darksalmon:e9967a darkseagreen:8fbc8f darkslateblue:483d8b
darkslategray:2f4f4f darkslategrey:2f4f4f darkturquoise:00ced1 darkviolet:9400d3 deeppink:ff1493 deepskyblue:00bfff dimgray:696969 dimgrey:696969 dodgerblue:1e90ff firebrick:b22222 floralwhite:fffaf0
forestgreen:228b22 fuchsia:ff00ff gainsboro:dcdcdc ghostwhite:f8f8ff gold:ffd700 goldenrod:daa520 gray:808080 green:008000 greenyellow:adff2f grey:808080 honeydew:f0fff0 hotpink:ff69b4 indianred:cd5c5c
indigo:4b0082 ivory:fffff0 khaki:f0e68c lavender:e6e6fa lavenderblush:fff0f5 lawngreen:7cfc00 lemonchiffon:fffacd lightblue:add8e6 lightcoral:f08080 lightcyan:e0ffff lightgoldenrodyellow:fafad2
lightgray:d3d3d3 lightgreen:90ee90 lightgrey:d3d3d3 lightpink:ffb6c1 lightsalmon:ffa07a lightseagreen:20b2aa lightskyblue:87cefa lightslategray:778899 lightslategrey:778899 lightsteelblue:b0c4de
lightyellow:ffffe0 lime:00ff00 limegreen:32cd32 linen:faf0e6 magenta:ff00ff maroon:800000 mediumaquamarine:66cdaa mediumblue:0000cd mediumorchid:ba55d3 mediumpurple:9370db mediumseagreen:3cb371
mediumslateblue:7b68ee mediumspringgreen:00fa9a mediumturquoise:48d1cc mediumvioletred:c71585 midnightblue:191970 mintcream:f5fffa mistyrose:ffe4e1 moccasin:ffe4b5 navajowhite:ffdead navy:000080
oldlace:fdf5e6 olive:808000 olivedrab:6b8e23 orange:ffa500 orangered:ff4500 orchid:da70d6 palegoldenrod:eee8aa palegreen:98fb98 paleturquoise:afeeee palevioletred:db7093 papayawhip:ffefd5 peachpuff:ffdab9
peru:cd853f pink:ffc0cb plum:dda0dd powderblue:b0e0e6 purple:800080 rebeccapurple:663399 red:ff0000 rosybrown:bc8f8f royalblue:4169e1 saddlebrown:8b4513 salmon:fa8072 sandybrown:f4a460 seagreen:2e8b57
seashell:fff5ee sienna:a0522d silver:c0c0c0 skyblue:87ceeb slateblue:6a5acd slategray:708090 slategrey:708090 snow:fffafa springgreen:00ff7f steelblue:4682b4 tan:d2b48c teal:008080 thistle:d8bfd8
tomato:ff6347 turquoise:40e0d0 violet:ee82ee wheat:f5deb3 white:ffffff whitesmoke:f5f5f5 yellow:ffff00 yellowgreen:9acd32""".split())


def parse(text, under=(255, 255, 255)):
    """The color as (r, g, b). A color that lets something through is mixed with the color under it."""
    t = " ".join(text.strip().lower().split())
    t = "#" + NAMES[t] if t in NAMES else t
    part = lambda x, full: float(x.rstrip("%")) / 100 * full if x.endswith("%") else float(x)
    if m := re.fullmatch(r"0x([0-9a-f]{2})([0-9a-f]{6})", t):
        t = f"#{m[2]}{m[1]}"
    if m := re.fullmatch(r"#?([0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})", t):
        h = m[1] if len(m[1]) > 4 else "".join(c * 2 for c in m[1])
        color, alpha = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)), int(h[6:] or "ff", 16) / 255
    else:
        m = re.fullmatch(r"(?:(rgb|hsl|oklch|oklab)a?\()?([^()]+?)\)?", t)
        x = re.split(r"[\s,/]+", m[2].strip()) if m else []
        kind = m and (m[1] or ("hsl" if len(x) in (3, 4) and x[1].endswith("%") and x[2].endswith("%") else ""))  # 210 40% 98% stands in many style sheets
        if not kind or len(x) not in (3, 4) or not all(re.fullmatch(r"-?(\d+\.?\d*|\.\d+)(%|deg)?|none", v) for v in x):
            raise ValueError(f"cannot read the color {text!r}; write it like #1a2b3c")
        x = ["0" if v == "none" else v.replace("deg", "") for v in x]
        alpha = min(max(part(x[3], 1), 0), 1) if len(x) == 4 else 1
        if kind == "rgb":
            color = tuple(round(part(v, 255)) for v in x[:3])
        elif kind == "hsl":
            hue, light = float(x[0]) % 360 / 30, part(x[2], 1) if x[2].endswith("%") else float(x[2]) / 100
            strong = (part(x[1], 1) if x[1].endswith("%") else float(x[1]) / 100) * min(light, 1 - light)
            color = tuple(round(255 * (light - strong * max(-1, min((n + hue) % 12 - 3, 9 - (n + hue) % 12, 1)))) for n in (0, 8, 4))
        else:
            light, a, b = part(x[0], 1), part(x[1], 0.4), float(x[2].rstrip("%")) if kind == "oklch" else part(x[2], 0.4)
            if kind == "oklch":
                a, b = a * math.cos(math.radians(b)), a * math.sin(math.radians(b))
            color = next(c for k in range(100, -1, -1) if (c := from_oklab(min(max(light, 0), 1), a * k / 100, b * k / 100)))
    if any(not 0 <= v <= 255 for v in color):
        raise ValueError(f"cannot read the color {text!r}; the numbers of rgb() go from 0 to 255")
    return tuple(round(alpha * v + (1 - alpha) * u) for v, u in zip(color, under))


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


def report(name, text, back, kind, aaa, quiet=False):
    need = {(False, False): 4.5, (True, False): 3, (False, True): 7, (True, True): 4.5}[kind in ("large", "ui"), aaa and kind != "ui"]
    r = ratio(text, back)
    shown = math.floor(r * 100) / 100
    ok = r >= need
    if ok and quiet:
        return ok
    print(f"{'pass' if ok else 'FAIL'}  {shown:.2f} (needs {need:g})  {name + ': ' if name else ''}{tohex(text)} on {tohex(back)}")
    if not ok:
        for label, c in (("change the text to", repair(text, back, need)), ("or the background to", repair(back, text, need))):
            other = back if "text" in label else text
            if c:
                print(f"      {label} {tohex(c)} ({math.floor(ratio(c, other) * 100) / 100:.2f})")
    return ok


def rules(css, around=()):
    """(selector, {property: value}, dark?) of every rule, also inside @media and nested rules."""
    at, start, own = 0, 0, []
    while at < len(css):
        c = css[at]
        if c == ";":
            own.append(css[start:at])
            start = at + 1
        elif c == "{":
            deep, end = 1, at + 1
            while end < len(css) and deep:
                deep += {"{": 1, "}": -1}.get(css[end], 0)
                end += 1
            yield from rules(css[at + 1:end - 1], (*around, css[start:at].strip()))
            at, start = end - 1, end
        at += 1
    own.append(css[start:])
    found = {k.strip().lower() if not k.strip().startswith("--") else k.strip(): v.replace("!important", "").strip() for k, _, v in (x.partition(":") for x in own if ":" in x)}
    names = [x for x in around if not x.startswith("@")]
    if found and (names or any(x.startswith("@theme") for x in around)):
        dark = any(re.search(r"prefers-color-scheme:\s*dark", x) or re.search(r"[.\"'=]dark\b", x) for x in around)
        yield re.sub(r"\s+", " ", " ".join(names)) or ":root", found, dark


def style_sheet(css, aaa):
    """Tests every rule that sets a text color or a background. What another rule changes on the same element is not known here."""
    found, ok, tried, pictures, unread = list(rules(re.sub(r"/\*.*?\*/", "", css, flags=re.S))), True, 0, 0, set()
    main_rule = lambda s: any(re.fullmatch(r"(\*|html|body|:root)([.\[:][\w=\"'\]:-]*)?", x.strip()) for x in s.split(","))
    for dark in (False, True):
        if dark and not any(d for _, _, d in found):
            break
        known = {k: v for theme in (False, dark) for _, r, d in found if d == theme for k, v in r.items() if k.startswith("--")}

        def solved(value, depth=0):
            return value if depth > 9 or "var(" not in value else solved(re.sub(r"var\(\s*(--[\w-]+)\s*(?:,([^()]*(?:\([^()]*\))?[^()]*))?\)", lambda m: known.get(m[1], m[2] or "?"), value), depth + 1)

        def color(value, under):
            """The color in the value of color, background or background-color, None for none, False for a picture."""
            value = solved(value)
            if re.search(r"url\(|gradient\(", value):
                return False
            for word in [value, *re.findall(r"#[0-9a-fA-F]{3,8}|[a-z]+\([^()]*\)|[a-z]+", value)]:
                if word in ("transparent", "none", "inherit", "initial", "unset", "currentcolor", "currentColor", "revert"):
                    return None
                try:
                    return parse(word, under)
                except (ValueError, StopIteration):
                    pass
            unread.add(value)
        back_of = lambda r, under: color(r.get("background-color") or r.get("background") or "none", under)
        page, ink = ((18, 18, 18), (255, 255, 255)) if dark and any(d and "color-scheme" in r for _, r, d in found) else ((255, 255, 255), (0, 0, 0))
        for _, r in ((s, r) for theme in (False, dark) for s, r, d in found if d == theme and main_rule(s)):
            page = back_of(r, page) or page
            ink = r.get("color") and color(r["color"], page) or ink
        own = {x.strip(): back for name, r, d in found if d <= dark for x in name.split(",") if (back := back_of(r, page))}

        def behind(name):
            """The background of .card for .card .title, and of .btn for .btn:hover."""
            name = name.split(",")[0].strip()
            while name and name not in own:
                shorter = re.sub(r"(::?[\w-]+(\([^)]*\))?|[\s>+~]+[^\s>+~]+|\.[\w-]+|\[[^\]]*\])$", "", name).strip()
                name = shorter if shorter != name else ""
            return own.get(name)
        pairs = defaultdict(list)
        for name, r, d in found:
            if d != dark and not dark or not {"color", "background", "background-color"} & set(r):
                continue
            back = back_of(r, page)
            if back is False:
                pictures += 1
                continue
            page_behind = not back and not behind(name)
            back = back or behind(name) or page
            text = color(r["color"], back) if "color" in r else ink if not main_rule(name) else None
            if text:
                size = re.fullmatch(r"([\d.]+)(px|r?em|pt)", solved(r.get("font-size", "")))
                size = float(size[1]) * {"px": 1, "rem": 16, "em": 16, "pt": 4 / 3}[size[2]] if size else 16
                large = size >= 24 or size >= 18.66 and re.search(r"bold|[789]00", r.get("font-weight", ""))
                pairs[text, back, "large" if large else ""].append(name + " (on the background of the page)" * page_behind)
        for (text, back, kind), names in pairs.items():
            tried += 1
            ok &= report(("dark: " if dark else "") + "; ".join(names[:3]) + (f" and {len(names) - 3} more" if len(names) > 3 else ""), text, back, kind, aaa, quiet=True)
    print(f"\n{tried} pairs of colors tested" + ("" if ok else ", the failing ones are above") + (f". {pictures} rules put text on a picture or gradient: test the lightest and darkest spot by hand" if pictures else ""))
    if unread:
        print(f"could not read: {', '.join(sorted(unread)[:5])}")
    print("A style sheet does not tell which background an element ends up on. Look at every pair that fails, and at text inside colored boxes.")
    return ok


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("text", help="text color, a style sheet, a web page or a table of pairs")
    p.add_argument("background", nargs="?")
    p.add_argument("--large", action="store_true")
    p.add_argument("--ui", action="store_true")
    p.add_argument("--aaa", action="store_true", help="the stricter level")
    a = p.parse_args()
    try:
        if a.background:
            back = parse(a.background)
            ok = report("", parse(a.text, back), back, "ui" if a.ui else "large" if a.large else "", a.aaa)
        elif re.search(r"\.(css|html?|vue|svelte)$", a.text, re.I):
            with open(a.text, encoding="utf-8-sig", errors="replace") as f:
                css = f.read()
            if not a.text.lower().endswith(".css"):
                css = "\n".join(re.findall(r"<style\b[^>]*>(.*?)</style>", css, re.S | re.I))
                if not css.strip():
                    sys.exit("error: the page has no styles of its own. Give the .css file")
            ok = style_sheet(css, a.aaa)
        else:
            rows = fields(a.text, ("text", "background"))
            results = []
            for _, r in rows:
                back = parse(r["background"])
                results.append(report(r.get("name", ""), parse(r["text"], back), back, r.get("kind", "").lower(), a.aaa))
            print(f"\n{len(results)} pairs, {results.count(False)} fail")
            ok = all(results)
    except (ValueError, OSError) as e:
        sys.exit(f"error: {e}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
