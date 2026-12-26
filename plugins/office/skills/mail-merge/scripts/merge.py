#!/usr/bin/env python3
"""Fill a Word letter, certificate or text for every row of a table.

  python merge.py letter.docx people.xlsx -o letters --file "Letter {name}"          one Word file for each row
  python merge.py letter.docx people.xlsx -o all.docx                                one file to print, a new page for each row
  python merge.py mail.txt people.csv -o mails.xlsx                                  a text template: the table with a column more, the finished text

The template holds places such as {name} or «name» for the columns of the table (Excel, OpenDocument or CSV). An example behind | sets the form:
{date|31.12.2026} writes dates that way, {amount|1.234,50} numbers. A line that holds only empty places is left out.
"""
import argparse
import re
import sys
import zipfile
from collections import Counter
from decimal import InvalidOperation, ROUND_HALF_UP, Decimal
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from figures import dates, decimal_comma, number
from files import TEXTS, change_paragraphs, load, read, save, table

PLACE = re.compile(r"\{\{\s*([^{}|\n]{1,60}?)\s*(?:\|([^{}\n]{1,40}))?\}\}|\{\s*([^{}|\n]{1,60}?)\s*(?:\|([^{}\n]{1,40}))?\}|[«‹]\s*([^«»‹›|\n]{1,60}?)\s*(?:\|([^«»‹›\n]{1,40}))?[»›]")
GONE = "\ue000"  # stands in a paragraph that has to go
key = lambda name: re.sub(r"[\s_-]+", "_", name.strip().casefold())


def shape(value, example, comma, first):
    """The value in the form of an example: 31.12.2026, 12/31/26, 1.234,50 or 1,234."""
    digits = re.findall(r"\d+", example)
    if len(digits) == 3 and {"31", "12"} <= set(digits):
        [day], _ = dates([value], first)
        if not day:
            raise ValueError(f"cannot read the date {value!r}")
        return re.sub(r"\d+", lambda m: {"31": f"{day:%d}", "12": f"{day:%m}", "2026": f"{day:%Y}", "26": f"{day:%y}"}.get(m[0], m[0]), example)
    m = re.search(r"\d[\d.,' \u00a0\u202f’]*\d|\d", example)
    if not m:
        raise ValueError(f"cannot use {example!r} as an example. Write a date such as 31.12.2026 or a number such as 1.234,50")
    try:
        v = number(value, comma)
    except InvalidOperation:
        raise ValueError(f"cannot read the number {value!r}")
    signs = re.findall(r"[^\d]", m[0])
    tail = re.search(r"[.,](\d{1,2})$", m[0])
    places, between = len(tail[1]) if tail else 0, next((s for s in signs[:-1] or signs if not tail or len(signs) > 1), "")
    whole, _, rest = f"{abs(v).quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP):f}".partition(".")
    text = re.sub(r"(?<=\d)(?=(\d{3})+$)", between.replace("\\", ""), whole) + (tail[0][0] + rest if places else "")
    return example[:m.start()] + ("-" if v < 0 else "") + text + example[m.end():]


class Filler:
    """Fills the places of a text with the values of one row."""

    def __init__(self, rows, first):
        self.names = {key(c): c for c in rows.columns}
        self.comma = {c: decimal_comma([r[c] for _, r in rows], rows.mark) for c in rows.columns}
        self.first, self.row, self.empty, self.excel = first, {}, set(), not rows.mark

    def __call__(self, text):
        filled = []

        def put(m):
            name, example = (m[1] or m[3] or m[5]), (m[2] or m[4] or m[6])
            column = self.names.get(key(name))
            if column is None:
                return m[0]
            value = self.row[column]
            if value and example:
                value = shape(value, example.strip(), self.comma[column] and not self.excel, self.first)
            if not value:
                self.empty.add(column)
            filled.append(value)
            return value
        new = PLACE.sub(put, text)
        return GONE if filled and not any(filled) and not re.search(r"\w", new) else new


def without_empty_lines(xml):
    """Takes out the marked paragraphs. The first paragraph of a table cell has to stay, empty."""
    paragraph = rf"<w:p[ >](?:(?!<w:p[ >]|</w:p>).)*?{GONE}(?:(?!<w:p[ >]).)*?</w:p>"
    while (new := re.sub(rf"(?<=</w:p>){paragraph}", "", xml, count=1, flags=re.S)) != xml:
        xml = new
    return xml.replace(GONE, "")


def on_new_page(body):
    """The body of a letter that begins on a new page."""
    m = re.match(r"\s*<w:p(?: [^>]*)?>(<w:pPr>(?:<w:pStyle\b[^>]*/>|<w:keepNext\b[^>]*/>|<w:keepLines\b[^>]*/>)*)?", body)
    if not m:
        return '<w:p><w:r><w:br w:type="page"/></w:r></w:p>' + body
    if m[1]:
        return body[:m.end()] + "<w:pageBreakBefore/>" + body[m.end():]
    return body[:m.end()] + "<w:pPr><w:pageBreakBefore/></w:pPr>" + body[m.end():]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("template", help="a .docx file or a text")
    p.add_argument("table")
    p.add_argument("-o", "--out", default="merged", help="a folder, one .docx file for all, or for a text template a .xlsx or .csv file")
    p.add_argument("--file", help='names of the files in the folder, such as "Letter {name}"')
    p.add_argument("--check", action="store_true", help="only look for mistakes and show the first result")
    p.add_argument("--month-first", action="store_true", default=None, help="dates in the table are month/day/year")
    a = p.parse_args()
    rows, (kind, z, _) = table(a.table), load(a.template)
    if kind not in ("docx", "text"):
        sys.exit("error: the template must be a Word file (.docx) or a text. Save an old .doc or .odt as .docx first")
    parts = {i.filename: z.read(i) for i in z.infolist()} if kind == "docx" else {}
    pages = {n: d.decode("utf-8") for n, d in parts.items() if TEXTS.fullmatch(n)} if parts else {"text": read(a.template)}
    seen = []

    def note_text(text):
        seen.append(text)
        return text
    for text in pages.values():
        change_paragraphs(text, note_text) if parts else note_text(text)
    fill = Filler(rows, a.month_first)
    used = [m[1] or m[3] or m[5] for t in seen for m in PLACE.finditer(t)]
    unknown = sorted({u for u in used if key(u) not in fill.names})
    if not used:
        sys.exit(f"error: the template holds no places such as {{{rows.columns[0]}}}. The table has: {', '.join(rows.columns)}")
    if unknown and len(unknown) == len(set(used)) or unknown and parts:
        sys.exit(f"error: the table has no column {', '.join(unknown)}. It has: {', '.join(rows.columns)}")
    tidy = (lambda v: v[:-1] if re.fullmatch(r"-?\d{1,3}\.\d{3}0", v) else v) if not rows.mark else (lambda v: v)  # files.py writes 1.234 from Excel as 1.2340, so that it is not read as 1234
    data = [(n, {c: tidy(v) for c, v in r.items()}) for n, r in rows if any(r.values())]
    if not data:
        sys.exit("error: the table has a header but no rows")
    one = parts and a.out.lower().endswith(".docx")
    if one and len(data) > 1 and any(PLACE.search(re.sub("<[^>]+>", "", t)) for n, t in pages.items() if n != "word/document.xml"):
        sys.exit("error: the header, footer or a footnote holds a place that differs for each row, and one file can have only one header. Write a folder: -o letters")

    def filled(n, row):
        fill.row, fill.empty = row, set()
        try:
            return {name: without_empty_lines(change_paragraphs(t, fill)) if parts else re.sub(rf"(?m)^{GONE}\n?", "", "\n".join(map(fill, t.split("\n")))) for name, t in pages.items()}, set(fill.empty)
        except ValueError as e:
            sys.exit(f"error: line {n} of the table: {e}")
    results = [(n, row, *filled(n, row)) for n, row in data]
    blank = Counter(c for *_, empty in results for c in empty)
    print(f"{len(results)} rows, {len(set(map(key, used)))} different places: {', '.join(dict.fromkeys(used))}")
    for column, count in blank.items():
        lines = [str(n) for n, *_, empty in results if column in empty]
        print(f"check  {column} is empty on line{'s' * (count > 1)} {', '.join(lines[:15])}{' ...' * (count > 15)}")
    again = [rows.columns[i] for i in range(len(rows.columns)) if key(rows.columns[i]) not in map(key, used)]
    if again:
        print(f"not used from the table: {', '.join(again)}")
    first = results[0][2]
    shown = []
    for text in first.values():
        change_paragraphs(text, lambda t: shown.append(t) or t) if parts else shown.append(text)
    print("\nthe first one:\n  " + "\n  ".join([x for t in shown for x in t.splitlines() if x.strip()][:14]))
    if a.check:
        return
    if not parts and a.out.lower().endswith((".xlsx", ".csv")):
        save(a.out, [[*rows.columns, "text"], *([*row.values(), pages_["text"].strip("\n")] for _, row, pages_, _ in results)], "Texts", rows.mark or ",")
        print(f"\nwritten to {a.out}")
        return

    def pack(target, texts):
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as out:
            for name, d in parts.items():
                out.writestr(name, texts[name].encode("utf-8") if name in texts else d)
    if one:
        name = "word/document.xml"
        start = re.search(r"<w:body>", pages[name]).end()
        end = pages[name].rindex("</w:body>")
        end_mark = re.search(r"<w:sectPr\b(?:(?!<w:sectPr\b).)*</w:sectPr>\s*$|<w:sectPr\b[^>]*/>\s*$", pages[name][start:end], re.S)
        closing = (end_mark[0] if end_mark else "") + pages[name][end:]
        bodies = []
        for i, (*_, texts, _) in enumerate(results):
            body = texts[name][start:len(texts[name]) - len(closing)]
            if i:  # names and numbers that may stand only once in a file
                body = on_new_page(re.sub(r'<w:bookmark(?:Start|End)\b[^>]*/>| w14:(?:paraId|textId)="[^"]*"', "", body))
                body = re.sub(r'(<(?:wp:docPr|pic:cNvPr)\b[^>]*?\bid=")(\d+)', lambda m: f"{m[1]}{int(m[2]) + 1000 * i}", body)
            bodies.append(body)
        pack(a.out, {**results[0][2], name: pages[name][:start] + "".join(bodies) + closing})
        print(f"\n{len(results)} letters in {a.out}")
        return
    folder, taken = Path(a.out), Counter()
    folder.mkdir(parents=True, exist_ok=True)
    end = ".docx" if parts else Path(a.template).suffix or ".txt"
    for i, (n, row, texts, _) in enumerate(results, 1):
        fill.row = row
        name = fill(a.file).replace(GONE, "") if a.file else f"{i:0{len(str(len(results)))}} {next((v for v in row.values() if v), '')}"
        name = " ".join(re.sub(r'[\\/:*?"<>|\x00-\x1f]+', " ", re.sub(r"\.(docx|txt|md|html)$", "", name)).split()).strip(" .")[:100] or f"{i}"
        taken[name.casefold()] += 1
        target = folder / f"{name}{f' ({taken[name.casefold()]})' if taken[name.casefold()] > 1 else ''}{end}"
        if parts:
            pack(target, texts)
        else:
            target.write_text(texts["text"], encoding="utf-8")
    print(f"\n{len(results)} files in {folder}, such as {target.name}")


if __name__ == "__main__":
    main()
