#!/usr/bin/env python3
"""Find what is broken in a CSV file, and write a clean copy.

  python csv_doctor.py data.csv
  python csv_doctor.py data.csv --fix clean.csv
"""
import argparse
import csv
import io
import re
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")
csv.field_size_limit(10 ** 9)
NUMBER = re.compile(r"[+-]?(\d{1,3}([ ,.'\u00a0\u202f])\d{3}(\2\d{3})*|\d+)([.,]\d+)?")
DATES = {"2026-12-31": r"\d{4}-\d{1,2}-\d{1,2}([T ].*)?", "31/12/2026": r"\d{1,2}/\d{1,2}/\d{2,4}", "31.12.2026": r"\d{1,2}\.\d{1,2}\.\d{2,4}",
         "31-12-2026": r"\d{1,2}-\d{1,2}-\d{2,4}", "31 Dec 2026": r"\d{1,2} [A-Za-z]{3,9} \d{2,4}"}


def decode(raw):
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16"), "utf-16"
    try:
        return raw.decode("utf-8-sig"), "utf-8"
    except UnicodeDecodeError:
        # Arabic Windows text is mostly bytes from C7 to ED; Western text has single accented letters.
        high = [b for b in raw if b > 127]
        arabic = sum(0xC1 <= b <= 0xED for b in high) > 0.9 * len(high) and re.search(rb"[\xc1-\xed]{3}", raw)
        enc = "cp1256" if arabic else "cp1252"
        return raw.decode(enc, errors="replace"), enc


def separator(text):
    best, score = ",", -1
    for d in ",;\t|":
        sizes = Counter(len(r) for r in csv.reader(io.StringIO(text[:200_000], newline=""), delimiter=d) if r)
        size, n = sizes.most_common(1)[0] if sizes else (1, 0)
        s = (n / max(sum(sizes.values()), 1)) * min(size, 20) if size > 1 else 0
        if s > score:
            best, score = d, s
    return best


def lines(numbers, most=8):
    return ", ".join(map(str, numbers[:most])) + (f" and {len(numbers) - most} more" if len(numbers) > most else "")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("--fix", metavar="NEW_FILE")
    a = p.parse_args()
    text, enc = decode(open(a.file, "rb").read())
    if not text.strip():
        sys.exit("error: the file is empty")
    sep = separator(text)
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=sep)
    rows, before = [], 0
    for r in reader:
        rows.append((before + 1, r))
        before = reader.line_num
    empty = [n for n, r in rows if not any(c.strip() for c in r)]
    rows = [(n, r) for n, r in rows if any(c.strip() for c in r)]
    head, body = [c.strip() for c in rows[0][1]], rows[1:]
    width, bad, notes = len(head), [], []
    shifted = [n for n, r in body if len(r) != width]
    if shifted:
        bad.append(f"shifted rows: the header has {width} columns, but not lines {lines(shifted)}")
    if enc != "utf-8":
        notes.append(f"encoding is {enc}, not UTF-8: letters may break in other programs")
    if "\ufffd" in text:
        bad.append(f"{text.count(chr(0xFFFD))} characters are already destroyed (shown as \ufffd)")
    twice = [h for h, n in Counter(head).items() if n > 1 and h]
    if twice:
        bad.append(f"column names used twice: {', '.join(twice)}")
    if "" in head:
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
    blank = []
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
            if slashed and all(x <= 12 and y <= 12 for x, y in slashed):
                notes.append(f"{label}: 03/04 could be 3 April or March 4; no line settles it")
            elif any(x > 12 for x, _ in slashed) and any(y > 12 for _, y in slashed):
                bad.append(f"{label}: some dates put the day first and some the month")
            continue
        numbers = [(n, c, NUMBER.fullmatch(c)) for n, c in cells]
        odd = [n for n, _, m in numbers if not m]
        if len(numbers) - len(odd) > 0.8 * len(cells):
            if odd:
                bad.append(f"{label}: text among the numbers on lines {lines(odd)}")
            ends = {m[4][0] for _, _, m in numbers if m and m[4]}
            if len(ends) > 1:
                bad.append(f"{label}: both a point and a comma are used for decimals")
            if any(re.fullmatch(r"0\d+", c) for _, c in cells):
                notes.append(f"{label}: values start with 0; open the file with this column as text, or the zeros disappear")
            elif any(m and m[2] for _, _, m in numbers):
                notes.append(f"{label}: numbers contain thousands separators, so some programs read them as text")
        formula = [n for n, c in cells if c[0] in "=@" or (c[0] in "+-" and not re.fullmatch(r"[+-][\d\s().,/-]+%?", c))]
        if formula:
            notes.append(f"{label}: starts with = + - or @ on lines {lines(formula)}; a spreadsheet may run it as a formula")
    if blank:
        notes.append("empty columns: " + ", ".join(head[i] or str(i + 1) for i in blank))
    print(f"{len(body)} rows, {width} columns, separator {'tab' if sep == chr(9) else sep!r}, {enc}\n")
    print("\n".join([f"PROBLEM  {x}" for x in bad] + [f"note     {x}" for x in notes]) or "Nothing wrong found.")
    if a.fix:
        seen, names = Counter(), []
        for i, h in enumerate(head):
            h = h or f"column_{i + 1}"
            seen[h] += 1
            names.append(h if seen[h] == 1 else f"{h}_{seen[h]}")
        keep = [i for i in range(width) if i not in blank]
        with open(a.fix, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow([names[i] for i in keep])
            w.writerows([r[i].strip() for i in keep] if len(r) == width else [c.strip() for c in r] for _, r in body)
        print(f"\nclean copy written to {a.fix}" + (f"; repair lines {lines(shifted)} of the original by hand" if shifted else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    try:
        main()
    except csv.Error as e:
        sys.exit(f"error: this does not look like a CSV file ({e})")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
