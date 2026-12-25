#!/usr/bin/env python3
"""Replace private values in a text with labels, and put them back later if needed.

  python redact.py letter.txt -o letter.safe.txt --name "Ali Hassan" --names more.txt
  python redact.py letter.txt -o letter.safe.txt --map private-map.json
  python redact.py answer.txt -o answer.full.txt --restore private-map.json
"""
import argparse
import json
import re
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")
DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
DATE = re.compile(r"\d{4}[-/.]\d{1,2}[-/.]\d{1,2}|\d{1,2}[-/.]\d{1,2}[-/.]\d{4}")


def luhn(s):
    d = [int(c) for c in s if c.isdigit()][::-1]
    return 13 <= len(d) <= 19 and len(set(d)) > 1 and sum(x if i % 2 == 0 else sum(divmod(2 * x, 10)) for i, x in enumerate(d)) % 10 == 0


def iban_end(s):
    """The longest start of s that is a valid IBAN; the pattern may have swallowed the word after it."""
    for end in range(len(s), 14, -1):
        t = s[:end].replace(" ", "")
        if s[end - 1] != " " and 15 <= len(t) <= 34 and int("".join(str(int(c, 36)) for c in t[4:] + t[:4])) % 97 == 1:
            return end


def phone(s):
    n = sum(c.isdigit() for c in s)
    return 8 <= n <= 15 and not DATE.search(s) and (s[0] in "+0" or bool(re.search(r"\d[ ().-]+\d", s)) and n >= 9)


PATTERNS = [
    ("KEY", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----|\b(?:sk|rk|pk)[-_][\w-]{20,}|\bgh[pousr]_\w{30,}"
                       r"|\bgithub_pat_\w{30,}|\bAKIA[0-9A-Z]{16}\b|\bAIza[\w-]{35}|\bxox[abprs]-[\w-]{10,}|\beyJ[\w-]{10,}\.[\w-]{10,}\.[\w-]{5,}", re.S), None),
    ("EMAIL", re.compile(r"[\w.+%-]+@[\w-]+(?:\.[\w-]+)+"), None),
    ("IBAN", re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]){11,30}\b"), iban_end),
    ("CARD", re.compile(r"(?<![\w+])\d(?:[ -]?\d){12,18}(?!\w)"), lambda s: luhn(s) and len(s)),
    ("IP", re.compile(r"(?<![\w.])(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)(?![\w.]*\d)|(?<![\w:])(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}(?![\w:])"), None),
    ("PHONE", re.compile(r"(?<![\w.+])(?:\+|00)?\(?\d(?:[ ().-]{0,2}\d){7,14}(?!\w)"), lambda s: phone(s) and len(s)),
]


def redact(text, names):
    plain, spans = text.translate(DIGITS), []
    words = [("NAME", re.compile(rf"(?<!\w){re.escape(n.translate(DIGITS))}(?!\w)", re.I), None) for n in sorted(names, key=len, reverse=True)]
    for kind, pattern, check in words + PATTERNS:
        for m in pattern.finditer(plain):
            n = check(m[0]) if check else len(m[0])
            if n and not any(m.start() < e and s < m.start() + n for s, e, _ in spans):
                spans.append((m.start(), m.start() + n, kind))
    labels, values, out, at = {}, {}, [], 0
    count = Counter()
    for s, e, kind in sorted(spans):
        same = (kind, re.sub(r"[\s().-]", "", plain[s:e]).lower() if kind != "NAME" else plain[s:e].lower())
        if same not in labels:
            count[kind] += 1
            labels[same] = f"[{kind}_{count[kind]}]"
            values[labels[same]] = text[s:e]
        out += [text[at:s], labels[same]]
        at = e
    return "".join(out) + text[at:], values, Counter(k for _, _, k in spans)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("-o", "--out", required=True)
    p.add_argument("--name", action="append", default=[], help="a word or name to hide; repeat for more")
    p.add_argument("--names", help="a file with one name per line")
    p.add_argument("--map", help="save the hidden values here, to restore them later")
    p.add_argument("--restore", metavar="MAP", help="put the hidden values back")
    a = p.parse_args()
    try:
        text = open(a.file, encoding="utf-8-sig").read()
    except UnicodeDecodeError:
        sys.exit("error: this is not a UTF-8 text file")
    if a.restore:
        values = json.load(open(a.restore, encoding="utf-8"))
        done = re.sub(r"\[[A-Z]+_\d+\]", lambda m: values.get(m[0], m[0]), text)
        open(a.out, "w", encoding="utf-8").write(done)
        print(f"{sum(text.count(k) for k in values)} labels replaced, written to {a.out}")
        return
    names = a.name + (open(a.names, encoding="utf-8-sig").read().split("\n") if a.names else [])
    safe, values, kinds = redact(text, [n.strip() for n in names if n.strip()])
    open(a.out, "w", encoding="utf-8").write(safe)
    if a.map:
        json.dump(values, open(a.map, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for kind, n in sorted(kinds.items()):
        print(f"{kind.lower():6} {n} hidden, {sum(k.startswith('[' + kind + '_') for k in values)} different")
    if not kinds:
        print("nothing was hidden")
    left = len(re.findall(r"\d{6,}", safe.translate(DIGITS)))
    if left:
        print(f"check  {left} numbers with six or more digits were left in place")
    print(f"written to {a.out}" + (f"; keep {a.map} private" if a.map else ""))


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
