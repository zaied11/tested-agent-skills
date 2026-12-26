#!/usr/bin/env python3
"""Is a picture large enough for a print?

  python print_size.py photo.jpg --size a4 --bleed 3mm
  python print_size.py photo.jpg                          the largest good sizes
"""
import argparse
import re
import struct
import sys

sys.stdout.reconfigure(encoding="utf-8")
PAPER = {"a0": (84.1, 118.9), "a1": (59.4, 84.1), "a2": (42.0, 59.4), "a3": (29.7, 42.0), "a4": (21.0, 29.7), "a5": (14.8, 21.0), "a6": (10.5, 14.8), "a7": (7.4, 10.5),
         "b0": (100.0, 141.4), "b1": (70.7, 100.0), "b2": (50.0, 70.7), "b3": (35.3, 50.0), "b4": (25.0, 35.3), "b5": (17.6, 25.0), "b6": (12.5, 17.6),
         "jis-b3": (36.4, 51.5), "jis-b4": (25.7, 36.4), "jis-b5": (18.2, 25.7), "jis-b6": (12.8, 18.2),
         "letter": (21.59, 27.94), "legal": (21.59, 35.56), "tabloid": (27.94, 43.18), "ledger": (27.94, 43.18), "executive": (18.41, 26.67),
         "l": (8.9, 12.7), "2l": (12.7, 17.8), "kg": (10.2, 15.2), "hagaki": (10.0, 14.8), "business-card": (8.5, 5.5), "us-business-card": (8.89, 5.08)}


def pixels(path):
    """Width and height as the picture is shown, without any library."""
    with open(path, "rb") as f:
        d = f.read()
    if d[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", d[16:24])
    if d[:6] in (b"GIF87a", b"GIF89a"):
        return struct.unpack("<HH", d[6:10])
    if d[:4] == b"RIFF" and d[8:12] == b"WEBP":
        if d[12:16] == b"VP8X":
            return 1 + int.from_bytes(d[24:27], "little"), 1 + int.from_bytes(d[27:30], "little")
        if d[12:16] == b"VP8L":
            n = int.from_bytes(d[21:25], "little")
            return 1 + (n & 0x3FFF), 1 + (n >> 14 & 0x3FFF)
        return tuple(x & 0x3FFF for x in struct.unpack("<HH", d[26:30]))
    if d[:2] == b"\xff\xd8":
        i, turned = 2, False
        while i + 9 < len(d):
            if d[i] != 0xFF or d[i + 1] == 0xFF:
                i += 1
                continue
            m, n = d[i + 1], struct.unpack(">H", d[i + 2:i + 4])[0]
            if m == 0xE1 and d[i + 4:i + 10] == b"Exif\0\0":
                t = d[i + 10:i + 2 + n]
                e = "<" if t[:2] == b"II" else ">"
                at = struct.unpack(e + "I", t[4:8])[0]
                for k in range(struct.unpack(e + "H", t[at:at + 2])[0]):
                    tag, _, _, v = struct.unpack(e + "HHIH", t[at + 2 + 12 * k:at + 12 + 12 * k])
                    turned = turned or (tag == 0x0112 and v >= 5)
            if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack(">HH", d[i + 5:i + 9])
                return (h, w) if turned else (w, h)
            i += 2 + n
    raise ValueError("not a readable JPEG, PNG, GIF or WebP picture. Export an iPhone photo (HEIC) or a PDF page as JPEG or PNG first")


def length(text, default):
    m = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*(mm|cm|inch(?:es)?|in|\"|″)?", text.strip().lower())
    if not m:
        sys.exit(f"error: cannot read the length {text!r}")
    return float(m[1].replace(",", ".")) * {"mm": 0.1, "cm": 1}.get(m[2] or default, 2.54)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("--size", help="a4, letter, 10x15cm, 8x10in, 35x45mm, or " + ", ".join(list(PAPER)[8:]))
    p.add_argument("--bleed", default="0", help="extra edge that is cut off, such as 3mm")
    a = p.parse_args()
    try:
        w, h = pixels(a.file)
    except (OSError, ValueError, struct.error) as e:
        sys.exit(f"error: {e}")
    print(f"{w} x {h} pixels ({w * h / 1e6:.1f} megapixels)")
    if not a.size:
        for dpi, use in ((300, "in the hand"), (200, "still good"), (150, "poster, seen from over a meter")):
            print(f"{dpi} per inch, {use}: up to {w / dpi * 2.54:.1f} x {h / dpi * 2.54:.1f} cm ({w / dpi:.1f} x {h / dpi:.1f} in)")
        return
    s = re.sub(r"\s+", "-", a.size.strip().lower())
    inches = bool(re.search(r"in(ch(es)?)?$|[\"″]$", s)) or s in ("letter", "legal", "tabloid", "ledger", "executive", "us-business-card")
    if s in PAPER:
        size = PAPER[s]
    else:
        m = re.fullmatch(r"([\d.,]+)-?(?:mm|cm|in|\"|″)?-?[x×*]-?([\d.,]+)-?(mm|cm|inch(?:es)?|in|\"|″)?", s)
        if not m:
            sys.exit("error: write the size like a4, 10x15cm, 8x10in or 35x45mm")
        if not m[3]:
            sys.exit(f"error: write the unit too, {m[1]}x{m[2]}cm or {m[1]}x{m[2]}in: 4x6 is a photo in inches and a stamp in centimeters")
        size = tuple(length(x, m[3]) for x in m.groups()[:2])
    size = sorted(size) if h >= w else sorted(size, reverse=True)
    edge = length(a.bleed, "mm")
    pw, ph = (x + 2 * edge for x in size)
    dpi = min(w / pw, h / ph) * 2.54
    cut = 1 - dpi / 2.54 * pw * dpi / 2.54 * ph / (w * h)
    verdict = ("sharp, even close up" if dpi >= 295 else "good" if dpi >= 200 else "acceptable from a distance, soft in the hand" if dpi >= 150 else "too small, it will look blurred")
    print((f"on {size[0] / 2.54:g} x {size[1] / 2.54:g} in" if inches else f"on {size[0]:g} x {size[1]:g} cm") + (f" plus {edge * 10:g} mm on every side" if edge else "") + f": {dpi:.0f} pixels per inch, {verdict}")
    if cut > 0.005:
        side = "left and right" if w / pw > h / ph else "top and bottom"
        print(f"{cut * 100:.0f}% of the picture is cropped, at the {side}, because the shape differs")
    print(f"for 300 per inch this size needs {round(pw / 2.54 * 300)} x {round(ph / 2.54 * 300)} pixels")
    sys.exit(0 if dpi >= 150 else 1)


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
