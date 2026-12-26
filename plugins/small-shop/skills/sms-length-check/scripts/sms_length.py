#!/usr/bin/env python3
"""Count the parts of an SMS and find what makes it expensive.

  python sms_length.py "Your order is ready"
  python sms_length.py message.txt --price 0.05 --people 2000
  python sms_length.py "Hi {name}, your order {order} is ready" --table customers.xlsx --price 0.05 --out messages.xlsx     one message for every row
"""
import argparse
import os
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from files import read, save, table

GSM = set("@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞÆæßÉ !\"#¤%&'()*+,-./0123456789:;<=>?¡ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÑÜ§¿abcdefghijklmnopqrstuvwxyzäöñüà")
TWICE = set("^{}\\[~]|€\f")
SWAP = {"“": '"', "”": '"', "„": '"', "«": '"', "»": '"', "‘": "'", "’": "'", "‚": "'", "`": "'", "´": "'", "ʼ": "'", "–": "-", "—": "-",
        "‑": "-", "−": "-", "…": "...", "•": "-", "·": "-", "\u00a0": " ", "\u202f": " ", "\u2009": " ", "\u200b": "", "\u200e": "",
        "\u200f": "", "\ufeff": "", "\t": " ", "ç": "c", "ł": "l", "Ł": "L", "đ": "d", "Đ": "D", "ı": "i", "ð": "d", "Ð": "D", "þ": "th", "Þ": "Th",
        "œ": "oe", "Œ": "OE", "ĳ": "ij", "ħ": "h", "Ħ": "H", "ŧ": "t", "ŋ": "ng", "™": "TM", "×": "x", "₺": "TL", "₹": "Rs", "₽": "rub", "₫": "VND", "₴": "UAH", "₦": "NGN", "₱": "PHP", "₩": "KRW", "₪": "ILS"}
# Greek capitals are in the cheap alphabet, some of them under the Latin letter that looks the same
GREEK = dict(zip("ΑΒΕΖΗΙΚΜΝΟΡΤΥΧ", "ABEZHIKMNOPTYX"))


def swap(c):
    """A cheap replacement for one character, or None. Letters lose their accents: š becomes s, ộ becomes o."""
    if c in SWAP:
        return SWAP[c]
    base = "".join(x for x in unicodedata.normalize("NFD", c) if not unicodedata.combining(x))
    if "GREEK" in unicodedata.name(c, "") and base:
        up = base.upper()
        base = "".join(GREEK.get(x, x) for x in up)
    return base if base and base != c and all(x in GSM for x in base) else None


def parts(text):
    """(alphabet, size in units, number of parts, units free in the last part)"""
    plain = all(c in GSM or c in TWICE for c in text)
    cost = (lambda c: 2 if c in TWICE else 1) if plain else (lambda c: len(c.encode("utf-16-be")) // 2)
    one, many = (160, 153) if plain else (70, 67)
    size = sum(map(cost, text))
    if size <= one:
        return "plain" if plain else "unicode", size, 1 if size else 0, one - size
    n, used = 1, 0
    for c in text:
        if used + cost(c) > many:
            n, used = n + 1, 0
        used += cost(c)
    return "plain" if plain else "unicode", size, n, many - used


def campaign(text, path, price, out):
    """Fills {name} and other columns of a table into the text for every row, and counts the parts of each message."""
    rows, key = table(path), lambda c: re.sub(r"[\s_-]+", "_", c.strip().casefold())
    names = {key(c): c for c in rows.columns}
    wanted = re.findall(r"\{([^{}\n]{1,60})\}", text)
    lost = [w for w in wanted if key(w) not in names]
    if lost:
        sys.exit(f"error: the table has no column {lost[0]}. It has: {', '.join(rows.columns)}")
    made, blank = [], []
    for n, r in rows:
        blank += [n] * any(not r[names[key(w)]] for w in wanted)
        words = unicodedata.normalize("NFC", re.sub(r"\{([^{}\n]{1,60})\}", lambda m: r[names[key(m[1])]], text))
        made.append((n, r, words, parts(words)))
    if not made:
        sys.exit("error: the table has a header but no rows")
    count, total = Counter(p[2] for *_, p in made), sum(p[2] for *_, p in made)
    print(f"{len(made)} messages, {total} parts" + (f", {total * price:,.2f}" if price else ""))
    print("; ".join(f"{k} part{'s' if k > 1 else ''}: {c} messages" for k, c in sorted(count.items())))
    usual = count.most_common(1)[0][0]
    for n, _, words, p in sorted((m for m in made if m[3][2] > usual), key=lambda m: -m[3][1])[:5]:
        print(f"  line {n} needs {p[2]}: {p[1]} units in the {p[0]} alphabet  {words[:70]!r}")
    if blank:
        print(f"check  a value is missing on lines {', '.join(map(str, blank[:20]))}: {made[[m[0] for m in made].index(blank[0])][2][:70]!r}")
    if out:
        save(out, [[*rows.columns, "message", "parts"], *([*r.values(), words, p[2]] for _, r, words, p in made)], "Messages", rows.mark or ",")
        print(f"saved in {out}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("text", help="the message in quotes, or a text file")
    p.add_argument("--price", type=float, help="price of one part")
    p.add_argument("--people", type=int, default=1)
    p.add_argument("--table", help="customers as .xlsx, .ods or .csv; their columns fill the places such as {name}")
    p.add_argument("--out", help="with --table: save every finished message, as .xlsx or .csv")
    a = p.parse_args()
    text = unicodedata.normalize("NFC", read(a.text).rstrip("\n") if os.path.isfile(a.text) else a.text)
    if a.table:
        return campaign(text, a.table, a.price, a.out)
    kind, size, n, free = parts(text)
    if not n:
        sys.exit("error: the message is empty")
    cost = lambda k: f", {k * a.price * a.people:,.2f} for {a.people:,} people" if a.price else ""
    print(f"{n} part{'s' if n > 1 else ''}{cost(n)}")
    print(f"{size} units in the {kind} alphabet, room for {free} more in the last part")
    if n > 1:
        one, many = (160, 153) if kind == "plain" else (70, 67)
        print(f"to save a part, remove at least {size - (one if n == 2 else many * (n - 1))} units")
    odd = list(dict.fromkeys(c for c in text if c not in GSM and c not in TWICE))
    if odd:
        new = {c: swap(c) for c in odd}
        if any("GREEK" in unicodedata.name(c, "") for c in odd):  # a Greek text is cheap in capitals only, all of it
            new.update({c: swap(c) for c in set(text) if "GREEK" in unicodedata.name(c, "") and c not in GSM or c in GREEK})
        cheap = "".join(c if new.get(c) is None else new[c] for c in text)
        now = parts(cheap)
        if now[0] == "plain":
            print(f"\nthese characters force the short unicode limit: {' '.join(f'{c!r} -> {new[c]!r}' for c in odd[:30])}")
            print(f"with the replacements: {now[2]} part{'s' if now[2] > 1 else ''}{cost(now[2])}" + ("" if now[2] < n else ", so nothing is saved"))
            if now[2] < n:
                print(f"\n{cheap}")
        else:
            fixed = [c for c in odd if new[c] is None]
            print(f"\nneeds unicode because of {len(fixed)} different characters, such as {' '.join(fixed[:5])}")


if __name__ == "__main__":
    main()
