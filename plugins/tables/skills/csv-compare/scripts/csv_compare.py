#!/usr/bin/env python3
"""Show what changed between two versions of a table.

  python csv_compare.py old.csv new.csv --key id
  python csv_compare.py old.csv new.csv --key name,date --ignore updated_at --out changes.csv
"""
import argparse
import csv
import io
import re
import sys
import unicodedata
from collections import Counter
from decimal import Decimal, InvalidOperation

sys.stdout.reconfigure(encoding="utf-8")


def read(path):
    raw = open(path, "rb").read()
    try:
        text = unicodedata.normalize("NFC", raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"))  # é is saved in two ways
    except UnicodeDecodeError:
        sys.exit(f"error: {path} is not UTF-8. Convert it first, for example with the csv-doctor skill")
    first = text.split("\n", 1)[0]
    reader = csv.DictReader(io.StringIO(text, newline=""), delimiter=max(",;\t|", key=first.count))
    if not reader.fieldnames:
        sys.exit(f"error: {path} is empty")
    return reader.fieldnames, list(reader)


def same(a, b):
    a, b = (a or "").strip(), (b or "").strip()
    if a == b:
        return True
    a, b = (x.replace(",", ".") if re.fullmatch(r"[+-]?\d+,(\d\d?|\d{4,})", x) else x for x in (a, b))  # 7,0 and 7,00 are the same number
    try:
        return Decimal(a) == Decimal(b) and not (a.lstrip("+-").startswith("0") and a.isdigit()) and not (b.startswith("0") and b.isdigit())
    except InvalidOperation:
        return False


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("old")
    p.add_argument("new")
    p.add_argument("--key", required=True, help="column that identifies a row; several with commas")
    p.add_argument("--ignore", default="", help="columns to leave out, with commas")
    p.add_argument("--out", help="write every change to this file")
    p.add_argument("--top", type=int, default=20, help="lines to print for each kind")
    a = p.parse_args()
    keys, skip = [k.strip() for k in a.key.split(",")], {x.strip() for x in a.ignore.split(",")}
    tables, heads = [], []
    for path in (a.old, a.new):
        head, rows = read(path)
        for k in keys:
            if k not in head:
                sys.exit(f"error: {path} has no column {k!r}; it has: {', '.join(map(str, head))}")
        heads.append([c for c in head if c])
        ids = [tuple((r[k] or "").strip() for k in keys) for r in rows]
        twice = [" / ".join(i) or "(empty)" for i, n in Counter(ids).items() if n > 1]
        if twice:
            sys.exit(f"error: in {path} the key is not unique: {', '.join(twice[:8])}. Choose another key.")
        tables.append(dict(zip(ids, rows)))
    old, new = tables
    both = [c for c in heads[0] if c in heads[1] and c not in skip and c not in keys]
    added, gone = [i for i in new if i not in old], [i for i in old if i not in new]
    changes = [(i, c, (old[i][c] or "").strip(), (new[i][c] or "").strip()) for i in old if i in new for c in both if not same(old[i][c], new[i][c])]
    touched = {i for i, *_ in changes}
    print(f"{len(added)} new rows, {len(gone)} removed, {len(touched)} changed, {len(old) - len(gone) - len(touched)} the same")
    for label, x, y in (("columns only in the new file", 1, 0), ("columns only in the old file", 0, 1)):
        extra = [c for c in heads[x] if c not in heads[y]]
        if extra:
            print(f"{label}: {', '.join(extra)}")
    if changes:
        print("changed most: " + ", ".join(f"{c} ({n})" for c, n in Counter(c for _, c, _, _ in changes).most_common(5)))
    say = lambda i: " / ".join(i)
    for title, items in (("new", [say(i) for i in added]), ("removed", [say(i) for i in gone]), ("changed", [f"{say(i)}  {c}: {x or '(empty)'} -> {y or '(empty)'}" for i, c, x, y in changes])):
        if items:
            print(f"\n{title}:", *(f"  {x}" for x in items[:a.top]), *([f"  ... and {len(items) - a.top} more"] if len(items) > a.top else []), sep="\n")
    if a.out:
        with open(a.out, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow([*keys, "change", "column", "old", "new"])
            w.writerows([*i, "new", "", "", ""] for i in added)
            w.writerows([*i, "removed", "", "", ""] for i in gone)
            w.writerows([*i, "changed", c, x, y] for i, c, x, y in changes)
        print(f"\nwritten to {a.out}")
    sys.exit(1 if added or gone or changes else 0)


if __name__ == "__main__":
    try:
        main()
    except (UnicodeDecodeError, csv.Error):
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
