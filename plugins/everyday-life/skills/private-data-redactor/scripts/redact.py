#!/usr/bin/env python3
"""Replace private values in a text, a Word file or a table with labels, and put them back later if needed.

  python redact.py letter.txt -o letter.safe.txt --name "Ana Silva" --name 王小明 --names more.txt
  python redact.py contract.docx -o contract.safe.docx --names people.txt --dates             the form stays; authors, comments and old versions are cleaned too
  python redact.py customers.xlsx -o customers.safe.xlsx --column Name --column Address       whole columns of a table
  python redact.py letter.pdf -o letter.safe.txt --map private-map.json
  python redact.py answer.txt -o answer.full.txt --restore private-map.json
"""
import argparse
import json
import re
import sys
import unicodedata
import zipfile
from bisect import bisect_right
from collections import Counter
from decimal import Decimal
from html import unescape
from pathlib import Path
from xml.sax.saxutils import escape

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from files import load, note, read, rows, save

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


def find(text, names, columns=(), dates=False):
    """([(start, end, label)], {label: value}, Counter of kinds). columns: [(start, end, kind)] of cells that go as a whole."""
    plain, spans = digits(text), list(columns)
    words = [("NAME", named(n), None) for n in sorted(names, key=len, reverse=True)] + [("DATE", BORN, None)] * dates
    taken = sorted(spans)
    for kind, pattern, check in words + PATTERNS:
        for m in pattern.finditer(plain):
            at, found = (m.start("it"), m["it"]) if "it" in m.groupdict() else (m.start(), m[0])
            n = check(found) if check else len(found)
            i = bisect_right(taken, (at,))
            if n and not any(at < e and s < at + n for s, e, _ in taken[max(0, i - 1):i + 1]):
                spans.append((at, at + n, kind))
                taken.insert(i, spans[-1])
    labels, values, count = {}, {}, Counter()
    out = []
    for s, e, kind in taken:
        same = (kind, re.sub(r"[\s().-]", "", plain[s:e]).lower() if kind not in ("NAME", "DATE") and (s, e, kind) not in columns else " ".join(plain[s:e].lower().replace("\u0307", "").split()))
        if same not in labels:
            count[kind] += 1
            labels[same] = f"[{kind}_{count[kind]}]"
            values[labels[same]] = text[s:e]
        out.append((s, e, labels[same]))
    return out, values, Counter(k for _, _, k in taken)


def swap(text, start, spans):
    """What stays of a piece of the whole text that begins at start. A label stands where its value began."""
    out, at, end = [], start, start + len(text)
    for s, e, label in spans[max(0, bisect_right(spans, (start,)) - 1):]:
        if s >= end:
            break
        if e > start:
            out += [text[at - start:max(s, start) - start], label * (s >= start)]
            at = min(e, end)
    return "".join(out) + text[at - start:]


def redact(text, names, dates=False):
    text = unicodedata.normalize("NFC", text)
    spans, values, kinds = find(text, names, dates=dates)
    return swap(text, 0, spans), values, kinds


BORN = re.compile(r"(?<!\d)(?:\d{4}[-/.]\d{1,2}[-/.]\d{1,2}|\d{1,2}[-/.]\d{1,2}[-/.](?:\d{4}|\d\d)|\d{4}\s?[年년]\s?\d{1,2}\s?[月월]\s?\d{1,2}\s?[日일]|\d{1,2}(?:\.|st|nd|rd|th)? (?:de |of )?[^\W\d_]{3,12}\.?,? (?:de )?(?:1[89]|20)\d\d"
                  r"|[^\W\d_]{3,12}\.? \d{1,2}(?:st|nd|rd|th)?, (?:1[89]|20)\d\d)(?!\d)")
PIECE = re.compile(r"(<((?:w|a|m):(?:t|delText|instrText))(?: [^>]*)?>)([^<]*)(</\2>)|<w:(?:tab|br|cr)\b(?![^>]*w:pos)[^>]*/>|</(?:w|a):p>")


def word(z, target, names, dates, back=None):
    """Writes the Word file with labels instead of private values, everything else as it was. back: {label: value} to put the values back."""
    parts = {i.filename: z.read(i) for i in z.infolist()}
    inside = [n for n in parts if re.fullmatch(r"word/[\w/]+\.xml", n) and PIECE.search(parts[n].decode("utf-8", "replace"))]
    inside.sort(key=lambda n: (n != "word/document.xml", n))
    xml, places, whole, at = {n: parts[n].decode("utf-8") for n in inside}, [], [], 0
    for name in inside:  # one long text, so that a value that is cut into several pieces is found
        for m in PIECE.finditer(xml[name]):
            text = unicodedata.normalize("NFC", unescape(m[3])) if m[1] else "\n" if m[0].startswith("</") else " "
            if m[1]:
                places.append((name, m.span(), m[1], m[2], text, at))
            whole.append(text)
            at += len(text)
    whole = "".join(whole)
    if back:
        spans, values, kinds = [(m.start(), m.end(), back[m[0]]) for m in re.finditer(r"\[[A-Z]+_\d+\]", whole) if m[0] in back], back, Counter()
    else:
        spans, values, kinds = find(whole, names, dates=dates)
    new, done = {n: [] for n in inside}, dict.fromkeys(inside, 0)
    for name, (start, end), tag, kind, text, at in places:
        text = escape(swap(text, at, spans))
        tag = tag if "xml:space" in tag or text == text.strip() or not kind.startswith("w:") else tag[:-1] + ' xml:space="preserve">'
        new[name] += [xml[name][done[name]:start], tag, text, f"</{kind}>"]
        done[name] = end
    for name in inside:
        parts[name] = ("".join(new[name]) + xml[name][done[name]:]).encode("utf-8")
    if not back:
        parts = {n: hide_rest(n, d, values) for n, d in parts.items() if not n.startswith("docProps/thumbnail")}  # the thumbnail shows the first page
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as out:
        for name, data in parts.items():
            out.writestr(name, data)
    if not back:
        left = {n for n, d in parts.items() if n.endswith((".xml", ".rels")) for text in [unescape(re.sub(r"<[^>]*>", "", d.decode("utf-8", "replace")))] for v in values.values() if len(v) > 3 and v.casefold() in text.casefold()}
        if left:
            print(f"check  a hidden value still stands in {', '.join(sorted(left))}")
        unseen = [n for n in parts if n.startswith(("word/media/", "word/embeddings/"))]
        if unseen:
            print(f"check  {len(unseen)} pictures or attached files inside were not looked at, such as logos, signatures or scans")
    return whole, swap(whole, 0, spans), values, kinds


def hide_rest(name, data, values):
    """The places of a Word file that nobody sees on the page: authors, links, descriptions of pictures, properties."""
    if not name.endswith((".xml", ".rels")):
        return data
    text = data.decode("utf-8", "replace")
    if name.startswith("docProps/"):
        text = re.sub(r"<((?:dc:creator|cp:lastModifiedBy|Company|Manager|HyperlinkBase))>[^<]*</", r"<\1></", text)
        text = re.sub(r"<Relationship [^>]*thumbnail[^>]*/>", "", text)
    if name == "_rels/.rels":
        text = re.sub(r"<Relationship [^>]*thumbnail[^>]*/>", "", text)
    if name.startswith("word/"):
        text = re.sub(r'\b(w\d*:(?:author|initials|userId))="[^"]*"', r'\1="x"', text)
        text = re.sub(r'\b(descr|title)="[^"]*"', r'\1=""', text) if "drawing" in text or "pict" in text else text
    if name.endswith(".rels"):
        text = re.sub(r'Target="(?:mailto|tel|sms|file):[^"]*"', 'Target="about:blank"', text)
    for label, value in values.items():
        if len(value) > 3:
            for form in {value, value.replace(" ", "%20"), value.replace(" ", "")}:
                text = re.sub(rf"(?<!\w){re.escape(escape(form))}(?!\w)", label, text, flags=re.I)
    return text.encode("utf-8")


def sheet(path, names, columns, dates):
    """The rows of a table with labels, as (text before, rows after, values, kinds). columns: names of columns that go as a whole."""
    lines = [[unicodedata.normalize("NFC", c) for c in cells] for _, cells in rows(path)]
    top = next((i for i, r in enumerate(lines[:30]) if all(any(c.strip().casefold() == x.casefold() for c in r) for x in columns)), None)
    if columns and top is None:
        sys.exit(f"error: no row with the columns {', '.join(columns)}. The first rows are: " + " / ".join(", ".join(filter(None, r)) for r in lines[:3]))
    kinds = {i: re.sub("[^A-Z]", "", c.upper()) or "PRIVATE" for i, c in enumerate(lines[top]) if c.strip().casefold() in [x.casefold() for x in columns]} if columns else {}
    whole, starts, given, at = [], [], [], 0
    for y, r in enumerate(lines):
        for x, c in enumerate(r):
            starts.append(at)
            if x in kinds and y > top and c.strip():
                given.append((at, at + len(c), kinds[x]))
            whole.append(c + ("\n" if x == len(r) - 1 else "\t"))
            at += len(whole[-1])
    whole = "".join(whole)
    spans, values, count = find(whole, names, given, dates)
    place = iter(starts)
    real = lambda c: Decimal(c) if re.fullmatch(r"-?(0|[1-9]\d{0,14})(\.\d+)?", c) else c  # numbers stay numbers in Excel
    return whole, [[real(swap(c, next(place), spans)) for c in r] for r in lines], values, count


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file", help="text, Word, OpenDocument, Excel, CSV or PDF")
    p.add_argument("-o", "--out", required=True, help=".docx for a Word file, .xlsx or .csv for a table, otherwise text")
    p.add_argument("--name", action="append", default=[], help="a word or name to hide; repeat for more")
    p.add_argument("--names", help="a file with one name per line")
    p.add_argument("--column", action="append", default=[], help="a column of a table in which every cell is hidden; repeat for more")
    p.add_argument("--dates", action="store_true", help="hide every date, such as dates of birth")
    p.add_argument("--map", help="save the hidden values here, to restore them later")
    p.add_argument("--restore", metavar="MAP", help="put the hidden values back")
    a = p.parse_args()
    if Path(a.out).resolve() == Path(a.file.partition("#")[0]).resolve():
        sys.exit("error: give the result another name, so that the original stays")
    kind, content, _ = load(a.file)
    form = a.out.lower().rpartition(".")[2]
    if form in ("docx", "xlsx", "pdf", "odt", "ods") and not (form == "docx" and kind == "docx" or form == "xlsx" and (kind in ("xlsx", "ods", "xls") or a.file.lower().endswith((".csv", ".tsv")))):
        sys.exit(f"error: this file cannot be written as .{form}. Word files can become .docx, tables .xlsx or .csv, and everything can become .txt")
    if a.restore:
        values = json.load(open(a.restore, encoding="utf-8"))
        if form == "docx":
            whole = word(content, a.out, [], False, values)[0]
        else:
            whole = read(a.file)
            with open(a.out, "w", encoding="utf-8") as f:
                f.write(re.sub(r"\[[A-Z]+_\d+\]", lambda m: values.get(m[0], m[0]), whole))
        print(f"{sum(whole.count(k) for k in values)} labels replaced, written to {a.out}")
        return
    names = [n.strip() for n in a.name + (re.split("[\n;\t]", read(a.names)) if a.names else []) if n.strip()]
    if form == "docx":
        _, safe, values, kinds = word(content, a.out, names, a.dates)
    elif form == "xlsx" or a.column or kind in ("xlsx", "ods", "xls"):
        _, lines, values, kinds = sheet(a.file, names, a.column, a.dates)
        save(a.out, lines, "Table")
        safe = "\n".join("\t".join(map(str, r)) for r in lines)
        if kind in ("xlsx", "ods", "xls"):
            note("the new file holds the values of one sheet only. Formulas, comments, hidden sheets and the name of the author are gone")
    else:
        safe, values, kinds = redact(read(a.file), names, a.dates)
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(safe)
        if kind == "pdf":
            note("this is the text of the PDF. Pictures and scanned pages are not in it")
    if a.map:
        with open(a.map, "w", encoding="utf-8") as f:
            json.dump(values, f, ensure_ascii=False, indent=1)
    for kind, n in sorted(kinds.items()):
        print(f"{kind.lower():6} {n} hidden, {sum(k.startswith('[' + kind + '_') for k in values)} different")
    if not kinds:
        print("nothing was hidden")
    unit = "paragraphs" if form == "docx" else "rows" if form == "xlsx" or a.column else "lines"
    left = [n for n, line in enumerate(digits(safe).split("\n"), 1) for x in re.findall(r"\d(?:[ .-]?\d){5,}", line) if not date_like(x)]
    if left:
        print(f"check  {len(left)} numbers with six or more digits were left in place, on {unit} {', '.join(map(str, dict.fromkeys(left)))}")
    parts = [p for name in names for p in digits(unicodedata.normalize("NFC", name)).split() if len(p) > 2]
    near = [n for n, line in enumerate(digits(safe).split("\n"), 1) if any(p.casefold() in line.casefold() for p in parts)]
    if near:
        print(f"check  a part of a name still stands on {unit} {', '.join(map(str, near[:20]))}, perhaps with another ending or alone; add it with --name if it must go")
    print(f"written to {a.out}" + (f"; keep {a.map} private" if a.map else ""))


if __name__ == "__main__":
    main()
