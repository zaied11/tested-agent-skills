#!/usr/bin/env python3
"""Count the parts of an SMS and find what makes it expensive.

  python sms_length.py "Your order is ready"
  python sms_length.py message.txt --price 0.05 --people 2000
"""
import argparse
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
GSM = set("@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞÆæßÉ !\"#¤%&'()*+,-./0123456789:;<=>?¡ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÑÜ§¿abcdefghijklmnopqrstuvwxyzäöñüà")
TWICE = set("^{}\\[~]|€\f")
SWAP = {"“": '"', "”": '"', "„": '"', "«": '"', "»": '"', "‘": "'", "’": "'", "‚": "'", "`": "'", "´": "'", "–": "-", "—": "-",
        "‑": "-", "−": "-", "…": "...", "•": "-", "·": "-", "\u00a0": " ", "\u202f": " ", "\u2009": " ", "\u200b": "", "\u200e": "",
        "\u200f": "", "\ufeff": "", "\t": " ", "ç": "c", "ê": "e", "ë": "e", "á": "a", "â": "a", "ã": "a", "í": "i", "î": "i", "ï": "i",
        "ó": "o", "ô": "o", "õ": "o", "ú": "u", "û": "u", "ś": "s", "ł": "l", "ą": "a", "ę": "e", "ż": "z", "ź": "z", "ć": "c", "ń": "n",
        "š": "s", "č": "c", "ž": "z", "ğ": "g", "ı": "i", "İ": "I", "ş": "s", "™": "TM", "×": "x"}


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


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("text", help="the message in quotes, or a text file")
    p.add_argument("--price", type=float, help="price of one part")
    p.add_argument("--people", type=int, default=1)
    a = p.parse_args()
    text = open(a.text, encoding="utf-8-sig").read().rstrip("\n") if os.path.isfile(a.text) else a.text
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
        cheap = "".join(SWAP.get(c, c) if c in odd else c for c in text)
        now = parts(cheap)
        if now[0] == "plain":
            print(f"\nthese characters force the short unicode limit: {' '.join(f'{c!r} -> {SWAP[c]!r}' for c in odd)}")
            print(f"with the replacements: {now[2]} part{'s' if now[2] > 1 else ''}{cost(now[2])}" + ("" if now[2] < n else ", so nothing is saved"))
            if now[2] < n:
                print(f"\n{cheap}")
        else:
            fixed = [c for c in odd if c not in SWAP]
            print(f"\nneeds unicode because of {len(fixed)} different characters, such as {' '.join(fixed[:5])}")


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
