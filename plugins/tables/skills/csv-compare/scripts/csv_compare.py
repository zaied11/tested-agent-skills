#!/usr/bin/env python3
"""Show what changed between two versions of a table: Excel (.xlsx), OpenDocument (.ods) or CSV, also one of each.

  python csv_compare.py old.xlsx new.xlsx
  python csv_compare.py old.csv new.csv --key name,date --ignore updated_at --out changes.xlsx
"""
import argparse
import re
import sys
from collections import Counter
from decimal import InvalidOperation
from itertools import combinations
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from figures import apart, clock, dates, decimal_comma, number
from files import save, table


def whole(text, comma):
    """The number in a cell that holds nothing but a number and perhaps a currency, else None."""
    try:
        return None if re.search(r"\d.*[^\W\d_].*\d", text) else number(text, comma)
    except InvalidOperation:
        return None


def readings(old, new, marks):
    """What the cells of a column mean, as two lists, so that 7,0 equals 7.00 and 31/12/2026 equals 2026-12-31. Also: does the column hold numbers?"""
    full = [[c for c in side if c] for side in (old, new)]
    if not all(full) or old == new:
        return old, new, False
    if not any(re.fullmatch(r"[+-]?0\d+", c) for side in full for c in side):  # 007 is a code and not the number 7
        read = [[whole(c, comma) if c else None for c in side] for side, comma in ((side, decimal_comma(side, mark)) for side, mark in zip((old, new), marks))]
        if all(sum(x is not None for x in r) >= 0.9 * len(f) for r, f in zip(read, full)):
            return *([c if x is None else x for c, x in zip(side, r)] for side, r in zip((old, new), read)), True
    ways = []
    for first in (None, False, True):
        sides = []
        for side in (old, new):
            parts = [apart(c) for c in side]
            days, unclear = dates([d for d, _ in parts], first)
            if unclear or sum(d is not None for d in days) < 0.9 * sum(map(bool, side)):
                break
            sides.append([(d, clock(t) if t else None) if d else c for c, d, (_, t) in zip(side, days, parts)])
        if len(sides) == 2:
            ways.append(sides)
    if ways:
        best = max(ways, key=lambda s: len(set(s[0]) & set(s[1])))
        return *best, False
    return old, new, False


def key_of(rows, head):
    """The column, or two of them, that is filled and different in every row of both files and has the most values in common."""
    for size in (1, 2):
        found = []
        for names in combinations(head[:12], size):
            ids = [[tuple(r[k] for k in names) for r in side] for side in rows]
            if all(len(set(i)) == len(i) and all(all(x) for x in i) for i in ids):
                found.append((len(set(ids[0]) & set(ids[1])), names))
        if found and max(found)[0]:
            return list(max(found, key=lambda x: x[0])[1])
    sys.exit("error: no column is filled and different in every row. Name the columns that identify a row, such as --key name,date")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("old")
    p.add_argument("new")
    p.add_argument("--key", help="column that identifies a row; several with commas. Found by itself when it is left out")
    p.add_argument("--ignore", default="", help="columns to leave out, with commas")
    p.add_argument("--out", help="write every change to this .xlsx or .csv file")
    p.add_argument("--top", type=int, default=20, help="lines to print for each kind")
    a = p.parse_args()
    skip = {x.strip() for x in a.ignore.split(",")}
    found = [table(a.old), table(a.new)]
    heads, marks, rows = [t.columns for t in found], [t.mark for t in found], [[r for _, r in t] for t in found]
    if not set(heads[0]) & set(heads[1]):
        sys.exit(f"error: the files have no column in common. {a.old} has: {', '.join(heads[0])}. {a.new} has: {', '.join(heads[1])}")
    keys = [k.strip() for k in a.key.split(",")] if a.key else key_of(rows, [c for c in heads[0] if c in heads[1] and c not in skip])
    for path, head in ((a.old, heads[0]), (a.new, heads[1])):
        lost = [k for k in keys if k not in head]
        if lost:
            sys.exit(f"error: {path} has no column {lost[0]!r}; it has: {', '.join(head)}")
    both = [c for c in heads[0] if c in heads[1] and c not in skip]
    meaning, numeric = [{}, {}], set()
    for c in both:
        meaning[0][c], meaning[1][c], figures = readings([r[c] for r in rows[0]], [r[c] for r in rows[1]], marks)
        numeric |= {c} if figures else set()
    places, say = [], {}
    for side, path in enumerate((a.old, a.new)):
        ids = [tuple(meaning[side][k][i] for k in keys) for i in range(len(rows[side]))]
        say.update({i: " / ".join(r[k] for k in keys) for i, r in zip(ids, rows[side])})
        twice = [say[i] or "(empty)" for i, n in Counter(ids).items() if n > 1]
        if twice:
            sys.exit(f"error: in {path} the key is not unique: {', '.join(twice[:8])}. Choose another key, such as two columns: --key name,date")
        places.append({i: n for n, i in enumerate(ids)})
    old, new = places
    added, gone, changes = [i for i in new if i not in old], [i for i in old if i not in new], []
    moves = {}
    for i in (i for i in old if i in new):
        for c in (c for c in both if c not in keys):
            x, y = meaning[0][c][old[i]], meaning[1][c][new[i]]
            if x != y:
                changes.append((i, c, rows[0][old[i]][c], rows[1][new[i]][c]))
                if c in numeric and not isinstance(x, str) and not isinstance(y, str):
                    moves.setdefault(c, []).append((x, y))
    touched = {i for i, *_ in changes}
    print(f"{len(added)} new rows, {len(gone)} removed, {len(touched)} changed, {len(old) - len(gone) - len(touched)} the same" + ("" if a.key else f" (rows matched by {' and '.join(keys)})"))
    for label, x, y in (("columns only in the new file", 1, 0), ("columns only in the old file", 0, 1)):
        extra = [c for c in heads[x] if c not in heads[y]]
        if extra:
            print(f"{label}: {', '.join(extra)}")
    if changes:
        print("changed most: " + ", ".join(f"{c} ({n})" for c, n in Counter(c for _, c, _, _ in changes).most_common(5)))
    for c, pairs in moves.items():
        up, steps = sum(y > x for x, y in pairs), [(y - x) / abs(x) * 100 for x, y in pairs if x]
        print(f"{c}: {up} higher, {len(pairs) - up} lower" + (f", {sum(steps) / len(steps):+.1f}% on average" if steps else ""))
    more = lambda row: "".join(f"  {c}: {row[c]}" for c in [c for c in row if c not in keys and c not in skip and row[c]][:5])
    for title, items in (("new", [say[i] + more(rows[1][new[i]]) for i in added]), ("removed", [say[i] + more(rows[0][old[i]]) for i in gone]), ("changed", [f"{say[i]}  {c}: {x or '(empty)'} -> {y or '(empty)'}" for i, c, x, y in changes])):
        if items:
            print(f"\n{title}:", *(f"  {x}" for x in items[:a.top]), *([f"  ... and {len(items) - a.top} more"] if len(items) > a.top else []), sep="\n")
    if a.out:
        text = lambda i: say[i].split(" / ") if len(keys) > 1 and say[i].count(" / ") == len(keys) - 1 else [say[i]] + [""] * (len(keys) - 1)
        save(a.out, [[*keys, "change", "column", "old", "new"], *([*text(i), "new", "", "", ""] for i in added), *([*text(i), "removed", "", "", ""] for i in gone),
                     *([*text(i), "changed", c, x, y] for i, c, x, y in changes)], "Changes")
        print(f"\nwritten to {a.out}")
    sys.exit(1 if added or gone or changes else 0)


if __name__ == "__main__":
    main()
