#!/usr/bin/env python3
"""Find what is broken in a table (CSV, Excel or OpenDocument), and write a clean copy.

  python csv_doctor.py data.csv
  python csv_doctor.py data.csv --fix clean.csv                                       only what cannot change the meaning
  python csv_doctor.py data.csv --fix clean.xlsx --plain-dates --plain-numbers        an Excel file with real dates and numbers
"""
import argparse
import csv
import io
import re
import sys
from collections import Counter
from datetime import date
from decimal import InvalidOperation
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from figures import apart, clock, dates, decimal_comma, number
from files import decode, load, rows as rows_of, save, separator

NUMBER = re.compile(r"[+-]?(\d{1,3}([ ,.'’٬\u00a0\u202f])\d{3}(\2\d{3})*|\d{1,2}(?:,\d\d)+,\d{3}|\d+)([.,٫]\d+)?")  # 1,250.50 and 1.250,50 and India's 1,25,000
DATES = {"2026-12-31": r"\d{4}-\d{1,2}-\d{1,2}([T ].*)?", "31/12/2026": r"\d{1,2}/\d{1,2}/\d{2,4}", "31.12.2026": r"\d{1,2}\.\d{1,2}\.\d{2,4}",
         "31-12-2026": r"\d{1,2}-\d{1,2}-\d{2,4}", "31 Dec 2026": r"\d{1,2}[ .-]+(?:de )?[^\W\d_][^\d]{1,12}[ .-]\d{2,4}\D{0,3}", "2026年12月31日": r"\d{4}\s*[年년]\s*\d{1,2}\s*[月월]\s*\d{1,2}\s*[日일]?"}


def lines(numbers, most=8):
    return ", ".join(map(str, numbers[:most])) + (f" and {len(numbers) - most} more" if len(numbers) > most else "")


def plain_dates(cells, first):
    """({cell: date as 2026-12-31}, unclear) for a column of dates. A time of day stays behind the date."""
    parts = [apart(c) for c in cells]
    days, unclear = dates([d for d, _ in parts], first)
    hour = lambda t: "" if clock(t) is None else f" {clock(t) // 60:02}:{clock(t) % 60:02}"
    return {c: f"{d}{hour(t)}" for c, d, (_, t) in zip(cells, days, parts) if d and not (t and clock(t) is None)}, unclear


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("--fix", metavar="NEW_FILE", help="write a clean copy, .csv or .xlsx")
    p.add_argument("--plain-dates", action="store_true", help="in the copy, write all dates as 2026-12-31")
    p.add_argument("--day-first", dest="month_first", action="store_false", default=None, help="03/04 is 3 April")
    p.add_argument("--month-first", action="store_true", help="03/04 is March 4")
    p.add_argument("--plain-numbers", action="store_true", help="in the copy, write numbers as 1250.50, without thousands separators and currency signs")
    p.add_argument("--drop-copies", action="store_true", help="in the copy, keep only the first of several rows that are exactly the same")
    p.add_argument("--encoding", help="only when letters come out wrong; choose from the list that is printed")
    a = p.parse_args()
    kind, raw, _ = load(a.file)
    if kind == "text" and b"<table" not in raw[:5000].lower():
        text, enc, others = decode(raw, a.encoding)
        if not text.strip():
            sys.exit("error: the file is empty")
        sep = separator(text)
        reader, rows, before = csv.reader(io.StringIO(text, newline=""), delimiter=sep), [], 0
        for r in reader:
            rows.append((before + 1, r))
            before = reader.line_num
    else:
        rows, sep, enc, others = rows_of(a.file), "", "an Excel or similar file", []
        text = "\n".join(c for _, r in rows for c in r)
    empty = [n for n, r in rows if not any(c.strip() for c in r)]
    rows = [(n, r) for n, r in rows if any(c.strip() for c in r)]
    if not rows:
        sys.exit("error: the file is empty")
    if not sep:  # a sheet leaves out the empty cells at the end of a row
        most = max(len(r) for _, r in rows)
        rows = [(n, r + [""] * (most - len(r))) for n, r in rows]
    bad, notes = [], []
    usual = Counter(len([c for c in r if c.strip()]) for _, r in rows).most_common(1)[0][0]
    top = next((i for i, (_, r) in enumerate(rows[:20]) if len([c for c in r if c.strip()]) >= max(2, 0.6 * usual)), 0)
    if top:
        notes.append(f"{top} line{'s' * (top > 1)} above the table, such as {' '.join(filter(None, rows[0][1]))[:50]!r}; other programs take the first line for the header")
    head, body = [c.strip() for c in rows[top][1]], rows[top + 1:]
    width = len(head)
    shifted = [n for n, r in body if len(r) != width]
    if shifted:
        bad.append(f"shifted rows: the header has {width} columns, but not lines {lines(shifted)}")
    if sep and enc != "utf-8":
        notes.append(f"encoding is {enc}, not UTF-8: letters may break in other programs")
    if "\ufffd" in text:
        bad.append(f"{text.count(chr(0xFFFD))} characters are already destroyed (shown as \ufffd)")
    twice = [h for h, n in Counter(head).items() if n > 1 and h]
    if twice:
        bad.append(f"column names used twice: {', '.join(twice)}")
    if "" in head and (sep or any(r[head.index("")].strip() for _, r in body)):
        notes.append(f"column {head.index('') + 1} has no name")
    if empty:
        notes.append(f"{len(empty)} empty rows: lines {lines(empty)}")
    full = Counter(tuple(c.strip() for c in r) for _, r in body)
    again = sum(n - 1 for n in full.values() if n > 1)
    if again:
        notes.append(f"{again} rows are exact copies of another row")
    if any(c != c.strip() for _, r in body for c in r):
        notes.append("spaces before or after values, which break searches and joins")
    good = [(n, r) for n, r in body if len(r) == width]
    blank, new = [], {}  # new: {column: {cell: what the clean copy writes}}
    for i, name in enumerate(head):
        cells = [(n, r[i].strip()) for n, r in good if r[i].strip()]
        label = name or f"column {i + 1}"
        if not cells:
            if good:
                blank.append(i)
            continue
        cut = [n for n, c in cells if re.fullmatch(r"\d(?:[.,]\d+)?E\+\d+", c, re.I)]
        if cut:
            bad.append(f"{label}: long numbers cut by Excel (such as 1.23E+11) on lines {lines(cut)}")
        kinds = {k: [n for n, c in cells if re.fullmatch(rx, c)] for k, rx in DATES.items()}
        kinds = {k: v for k, v in kinds.items() if v}
        if sum(map(len, kinds.values())) > 0.6 * len(cells):
            if len(kinds) > 1:
                bad.append(f"{label}: dates in {len(kinds)} forms: " + "; ".join(f"{k} on {len(v)} lines (first {v[0]})" for k, v in kinds.items()))
            slashed = [[int(x) for x in re.findall(r"\d+", c)[:2]] for _, c in cells if re.fullmatch(DATES["31/12/2026"], c)]
            unclear = slashed and all(x <= 12 and y <= 12 for x, y in slashed)
            if unclear:
                notes.append(f"{label}: 03/04 could be 3 April or March 4; no line settles it")
            elif any(x > 12 for x, _ in slashed) and any(y > 12 for _, y in slashed):
                bad.append(f"{label}: some dates put the day first and some the month")
            if a.plain_dates:
                new[i], open_ = plain_dates([c for _, c in cells], a.month_first)
                if (open_ or unclear) and a.month_first is None:
                    sys.exit(f"error: the dates in {label} can be read in two ways. Ask, then add --day-first (03/04 is 3 April) or --month-first (03/04 is March 4)")
                left = [n for n, c in cells if c not in new[i]]
                if left:
                    notes.append(f"{label}: could not read the dates on lines {lines(left)}; they stay as they are")
            continue
        numbers = [(n, c, NUMBER.fullmatch(c)) for n, c in cells]
        odd = [n for n, _, m in numbers if not m]
        codes = any(re.fullmatch(r"[+-]?0\d+", c) for _, c in cells)
        if len(numbers) - len(odd) > 0.8 * len(cells):
            if odd:
                bad.append(f"{label}: text among the numbers on lines {lines(odd)}")
            ends = {m[4][0] for _, _, m in numbers if m and m[4]} - {"٫"}
            if len(ends) > 1:
                bad.append(f"{label}: both a point and a comma are used for decimals")
            if codes and sep:
                notes.append(f"{label}: values start with 0; open the file with this column as text, or the zeros disappear")
            elif any(m and m[2] for _, _, m in numbers):
                notes.append(f"{label}: numbers contain thousands separators, so some programs read them as text")
        if a.plain_numbers and not codes:
            comma, read = decimal_comma([c for _, c in cells], sep), {}
            for _, c in cells:
                try:
                    if not re.search(r"\d.*[^\W\d_].*\d|%", c) and not cut and len(re.sub(r"\D", "", c)) < 16:
                        read[c] = number(c, comma)
                except InvalidOperation:
                    pass
            if len([1 for _, c in cells if c in read]) > 0.8 * len(cells):
                new[i] = read
                left = [n for n, c in cells if c not in read]
                if left and not odd:
                    notes.append(f"{label}: could not read the numbers on lines {lines(left)}; they stay as they are")
        formula = [n for n, c in cells if c[0] in "=@" or (c[0] in "+-" and not re.fullmatch(r"[+-][\d\s().,/-]+%?", c))]
        if formula:
            notes.append(f"{label}: starts with = + - or @ on lines {lines(formula)}; a spreadsheet may run it as a formula")
    if blank and sep:
        notes.append("empty columns: " + ", ".join(head[i] or str(i + 1) for i in blank))
    print(f"{len(body)} rows, {width} columns" + (f", separator {'tab' if sep == chr(9) else sep!r}" if sep else "") + f", {enc}\n")
    print("\n".join([f"PROBLEM  {x}" for x in bad] + [f"note     {x}" for x in notes]) or "Nothing wrong found.")
    if len(others) > 1:
        print("\nThe file does not say which encoding it uses. Readings, the likeliest first; choose another with --encoding if the first is no language:")
        print("\n".join(f"  {e:10} {t}" for e, t in others))
    if a.fix:
        if Path(a.fix).resolve() == Path(a.file.partition("#")[0]).resolve():
            sys.exit("error: give the clean copy another name, so that the original stays as it is")
        seen, names, book, done = Counter(), [], a.fix.lower().endswith(".xlsx"), set()
        for i, h in enumerate(head):
            h = h or f"column_{i + 1}"
            seen[h] += 1
            names.append(h if seen[h] == 1 else f"{h}_{seen[h]}")
        keep, out, dropped = [i for i in range(width) if i not in blank], [], 0

        def cell(i, text):
            value = new.get(i, {}).get(text, text)
            return date.fromisoformat(value) if book and isinstance(value, str) and i in new and re.fullmatch(r"\d{4}-\d\d-\d\d", value) else value if book or isinstance(value, str) else format(value, "f")
        for _, r in body:
            r = [c.strip() for c in r]
            if a.drop_copies and tuple(r) in done:
                dropped += 1
                continue
            done.add(tuple(r))
            out.append([cell(i, r[i]) for i in keep] if len(r) == width else r)
        save(a.fix, [[names[i] for i in keep], *out])
        print(f"\nclean copy with {len(out)} rows written to {a.fix}" + (f", without {dropped} copies" if dropped else "") + (f"; repair lines {lines(shifted)} of the original by hand" if shifted else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
