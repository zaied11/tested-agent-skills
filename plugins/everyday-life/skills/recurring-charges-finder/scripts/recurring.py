#!/usr/bin/env python3
"""List the charges that repeat in a bank or card statement from any country.

  python recurring.py statement.xlsx
  python recurring.py january.csv february.csv march.csv --out subscriptions.xlsx
  python recurring.py statement.csv --date Datum --text Zweck --amount Betrag

Reads Excel (.xlsx), OpenDocument (.ods) and CSV files in any encoding.
"""
import argparse
import re
import sys
import unicodedata
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import median

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from figures import WORD
from files import save
from statement import statements

CADENCE = [("weekly", 6, 8, 52, 3), ("monthly", 26, 35, 12, 3), ("quarterly", 85, 97, 4, 3), ("yearly", 350, 380, 1, 2)]


def merchant(text):
    words = [w for w in WORD.findall(re.sub(r"\S*\d\S*", " ", unicodedata.normalize("NFC", text))) or WORD.findall(text)]
    return " ".join(words[:4]).casefold()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file", nargs="+")
    for k in ("date", "text", "amount"):
        p.add_argument(f"--{k}", help=f"name of the column with the {k}")
    p.add_argument("--month-first", action="store_true", default=None, help="dates are month/day/year")
    p.add_argument("--decimal", choices=[".", ","], help="the sign before the cents, when an amount was read wrong")
    p.add_argument("--encoding", help="only when letters come out wrong, such as cp1251")
    p.add_argument("--out", help="save the list as .xlsx or .csv")
    a = p.parse_args()
    s = statements(a.file, vars(a), a.encoding, a.month_first, a.decimal)
    items = s.items
    if not items:
        sys.exit("error: no charges with a date and an amount")
    end, by = max(d for d, _, _ in items), defaultdict(list)
    for d, t, v in sorted(items, key=lambda x: x[0]):
        by[merchant(t)].append((d, t, v))
    found = []
    for name, hits in by.items():
        gaps = [(b[0] - c[0]).days for b, c in zip(hits[1:], hits)]
        if not name or not gaps:
            continue
        for label, lo, hi, per_year, least in CADENCE:
            fit = sum(lo <= g <= hi for g in gaps)
            if len(hits) >= least and lo <= median(gaps) <= hi and fit >= 0.75 * len(gaps):
                values = [v for _, _, v in hits]
                mid = median(values)
                if all(abs(v - mid) <= mid * Decimal("0.35") for v in values):
                    note = []
                    if values[-1] > values[0]:
                        note.append(f"rose from {values[0]:,.2f}")
                    if (end - hits[-1][0]).days > 1.6 * median(gaps):
                        note.append("may have stopped")
                    found.append((values[-1] * per_year, name, label, values[-1], len(hits), hits[-1][0], ", ".join(note)))
                break
    found.sort(reverse=True)
    active = [f for f in found if "stopped" not in f[6]]
    print(s.how)
    print(f"{len(items)} charges read, {len(found)} repeat. Still running: {sum(f[0] for f in active):,.2f} a year\n")
    print("merchant | how often | last charge | a year | times | last date | note")
    for year, name, label, last, n, day, note in found:
        print(f"{name} | {label} | {last:,.2f} | {year:,.2f} | {n} | {day} | {note}")
    if a.out:
        save(a.out, [["merchant", "how often", "last charge", "a year", "times", "last date", "note"], *([name, label, last, year, n, day, note] for year, name, label, last, n, day, note in found)], "Repeating")
        print(f"\nsaved in {a.out}")
    if s.unsure:
        print("\nnote: the dates could be day/month or month/day; read as day/month. Check one with the user, and use --month-first if needed.")
    if s.skipped:
        print(f"\nnote: {s.skipped} rows had no readable date or amount and were left out")


if __name__ == "__main__":
    main()
