#!/usr/bin/env python3
"""Replace private values in a text with labels, and put them back later if needed.

  python redact.py letter.txt -o letter.safe.txt --name "Ana Silva" --name 王小明 --names more.txt
  python redact.py letter.txt -o letter.safe.txt --map private-map.json
  python redact.py answer.txt -o answer.full.txt --restore private-map.json
"""
import argparse
import json
import re
import sys
import unicodedata
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")
DATE = re.compile(r"(?:\d{4}[-/.年]\d{1,2}[-/.月]\d{1,2}|\d{1,2}[-/.]\d{1,2}[-/.]\d{4})(?!\d)")
# These scripts write words without spaces, or add endings to a name, so a name is hidden wherever it stands.
JOINED = re.compile("[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af\u0e00-\u0eff\u1000-\u109f\u1780-\u17ff]")
LEFT, RIGHT = r"(?<![0-9A-Za-z_])", r"(?![0-9A-Za-z_])"


def digits(text):
    """The same text with 0-9 for the digits of every script; the length stays the same."""
    return "".join(str(int(c)) if c.isdecimal() and not c.isascii() else c for c in text)


def luhn(s):
    d = [int(c) for c in s if c.isdigit()][::-1]
    return 13 <= len(d) <= 19 and len(set(d)) > 1 and sum(x if i % 2 == 0 else sum(divmod(2 * x, 10)) for i, x in enumerate(d)) % 10 == 0


def iban_end(s):
    """The longest start of s that is a valid IBAN; the pattern may have swallowed the word after it."""
    for end in range(len(s), 14, -1):
        t = s[:end].replace(" ", "")
        if s[end - 1] != " " and 15 <= len(t) <= 34 and int("".join(str(int(c, 36)) for c in t[4:] + t[:4])) % 97 == 1:
            return end


def date_like(s):
    return bool(DATE.match(s.strip("() "))) and all(int(x) <= 31 for x in re.findall(r"\d+", s)[:3] if len(x) < 3)


def phone(s):
    """Is this a phone number and not a date or an amount such as 1 250 000?"""
    n = sum(c.isdigit() for c in s)
    if not 7 <= n <= 15 or date_like(s) or re.fullmatch(r"(1\d|20)\d\d ?- ?(1\d|20)\d\d", s):  # 1939-1945 are years
        return False
    if s[0] == "+" or s[0] == "0" and n > 7:
        return True
    grouped = re.fullmatch(r"\d{1,3}(?:([ .])\d{3})(?:\1\d{3})*", s)
    return bool(re.search(r"\d[ ().-]+\d", s)) and (n >= 9 or not grouped)


ID = "|".join((  # numbers of persons in the form their country prints them
    r"(?!000|666|9)\d{3}-(?!00)\d{2}-(?!0000)\d{4}",  # United States
    r"\d{3}\.\d{3}\.\d{3}-\d{2}|\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}",  # Brazil
    r"[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx]",  # China
    r"\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])-[1-8]\d{6}",  # Korea
    r"[2-9]\d{3}[ -]\d{4}[ -]\d{4}(?![ -]?\d)|[A-Z]{3}[ABCFGHJLPT][A-Z]\d{4}[A-Z]",  # India
    r"\d{8}-?[A-Z]|[XYZ]-?\d{7}-?[A-Z]",  # Spain
    r"[A-Z]{6}\d{2}[A-EHLMPR-T]\d{2}[A-Z]\d{3}[A-Z]",  # Italy
    r"[A-CEGHJ-PR-TW-Z][A-CEGHJ-NPR-TW-Z] ?\d{2} ?\d{2} ?\d{2} ?[A-D]",  # United Kingdom
    r"[A-Z]{4}\d{6}[HM][A-Z]{5}[0-9A-Z]\d",  # Mexico
    r"[12] ?\d{2} ?(?:0[1-9]|1[0-2]|[2-9]\d) ?\d[\dAB] ?\d{3} ?\d{3}(?: ?\d{2})?",  # France
    r"\d{1,2}\.\d{3}\.\d{3}-[\dkK]",  # Chile
))
PATTERNS = [
    ("KEY", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----|" + LEFT + r"(?:(?:sk|rk|pk)[-_][\w-]{20,}|gh[pousr]_[0-9A-Za-z]{30,}"
                       r"|github_pat_\w{30,}|AKIA[0-9A-Z]{16}|AIza[\w-]{35}|xox[abprs]-[\w-]{10,}|eyJ[\w-]{10,}\.[\w-]{10,}\.[\w-]{5,})", re.S), None),
    ("EMAIL", re.compile(r"[A-Za-z0-9._%+'-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+"), None),
    ("EMAIL", re.compile(r"[\w.+%-]+@[\w-]+(?:\.[\w-]+)+"), None),
    ("IBAN", re.compile(LEFT + r"[A-Z]{2}\d{2}(?: ?[A-Z0-9]){11,30}" + RIGHT), iban_end),
    ("ID", re.compile(LEFT + f"(?:{ID})" + RIGHT), lambda s: not date_like(s) and len(s)),
    ("CARD", re.compile(r"(?<![0-9A-Za-z_+])\d(?:[ -]?\d){12,18}" + RIGHT), lambda s: luhn(s) and len(s)),
    ("IP", re.compile(r"(?<![0-9A-Za-z_.])(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)(?![0-9A-Za-z_]|\.\d)|(?<![0-9A-Za-z_:])(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}(?![0-9A-Za-z_:])"), None),
    ("PHONE", re.compile(r"(?i:tel|phone|mobile|mob|cell|fax|whatsapp|call|téléphone|teléfono|telefone|celular|móvil|handy|telefon|telefono|тел|телефон|电话|電話|手机|手機|携帯|전화|휴대폰|โทร|फ़ोन|फोन|मोबाइल|ফোন|মোবাইল|هاتف|موبايل|جوال|تلفون|تلفن|موبایل|فون|טלפון|נייד|simu|điện thoại|telepon)"
                         r"\.?[\s:：]{0,3}(?P<it>\(?\d(?:[ ().-]{0,2}\d){4,14})" + RIGHT), lambda s: not date_like(s) and len(s)),
    ("PHONE", re.compile(r"(?<![0-9A-Za-z_.+])(?:\+|00)?\(?\d(?:[ ().-]{0,2}\d){6,14}" + RIGHT), lambda s: phone(s) and len(s)),
    ("NUMBER", re.compile(r"(?<![0-9A-Za-z_.,])\d{9,}(?![0-9A-Za-z_]|[.,]\d)"), None),
]


def named(name):
    """The pattern for a name. Spaces may be line breaks; in Arabic and Hebrew a small word such as "and" or "for" can be attached."""
    body = r"\s+".join(map(re.escape, digits(unicodedata.normalize("NFC", name)).split()))
    if JOINED.search(name):
        return re.compile(body, re.I)
    left = r"(?:(?<!\w)|(?<=\b[وفبلكس])|(?<=\b[ובלמכהש])|(?<=\bول)|(?<=\bوب)|(?<=\bفل))" if re.search("[\u0590-\u06ff]", name) else r"(?<!\w)"
    return re.compile(left + body + r"(?!\w)", re.I)


def redact(text, names):
    text = unicodedata.normalize("NFC", text)
    plain, spans = digits(text), []
    words = [("NAME", named(n), None) for n in sorted(names, key=len, reverse=True)]
    for kind, pattern, check in words + PATTERNS:
        for m in pattern.finditer(plain):
            at, found = (m.start("it"), m["it"]) if "it" in m.groupdict() else (m.start(), m[0])
            n = check(found) if check else len(found)
            if n and not any(at < e and s < at + n for s, e, _ in spans):
                spans.append((at, at + n, kind))
    labels, values, out, at = {}, {}, [], 0
    count = Counter()
    for s, e, kind in sorted(spans):
        same = (kind, re.sub(r"[\s().-]", "", plain[s:e]).lower() if kind != "NAME" else " ".join(plain[s:e].lower().replace("\u0307", "").split()))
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
    left = [n for n, line in enumerate(digits(safe).split("\n"), 1) for x in re.findall(r"\d(?:[ .-]?\d){5,}", line) if not date_like(x)]
    if left:
        print(f"check  {len(left)} numbers with six or more digits were left in place, on lines {', '.join(map(str, dict.fromkeys(left)))}")
    parts = [p for name in names for p in digits(unicodedata.normalize("NFC", name)).split() if len(p) > 2]
    near = [n for n, line in enumerate(digits(safe).split("\n"), 1) if any(p.casefold() in line.casefold() for p in parts)]
    if near:
        print(f"check  a part of a name still stands on lines {', '.join(map(str, near[:20]))}, perhaps with another ending or alone; add it with --name if it must go")
    print(f"written to {a.out}" + (f"; keep {a.map} private" if a.map else ""))


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
