#!/usr/bin/env python3
"""List the charges that repeat in a bank or card statement.

  python recurring.py statement.csv
  python recurring.py statement.csv --date Datum --text Zweck --amount Betrag
"""
import argparse
import csv
import io
import re
import sys
from collections import defaultdict
from datetime import date
from decimal import Decimal
from statistics import median

sys.stdout.reconfigure(encoding="utf-8")
CADENCE = [("weekly", 6, 8, 52, 3), ("monthly", 26, 35, 12, 3), ("quarterly", 85, 97, 4, 3), ("yearly", 350, 380, 1, 2)]
NAMES = {
    "date": "date datum fecha data transaction_date booking_date posted التاريخ تاريخ",
    "text": "description text merchant name details memo payee zweck verwendungszweck beschreibung concepto libelle الوصف البيان التفاصيل",
    "amount": "amount betrag importe montant importo value debit المبلغ القيمة",
}
DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩٫", "0123456789.")


def rows(path):
    raw = open(path, "rb").read()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:  # older exports: three high letters in a row are Arabic, single ones are accents
        text = raw.decode("cp1256" if re.search(rb"[\xc1-\xed]{3}", raw) else "cp1252", errors="replace")
    first = text.split("\n", 1)[0]
    return list(csv.DictReader(io.StringIO(text, newline=""), delimiter=max(",;\t|", key=first.count)))


def column(head, given, kind):
    if given:
        if given not in head:
            sys.exit(f"error: no column named {given!r}; the file has: {', '.join(head)}")
        return given
    words = NAMES[kind].split()
    for h in head:
        if h and re.sub(r"\W+", "_", h.strip().lower()) in words:
            return h
    for h in head:
        if h and any(w in h.lower() for w in words):
            return h
    sys.exit(f"error: cannot tell which column holds the {kind}; name it with --{kind}. The file has: {', '.join(head)}")


def number(text):
    t = (text or "").translate(DIGITS).strip()
    minus = t.startswith("(") or "-" in t or "\u2212" in t
    t = re.sub(r"[^\d.,]", "", t)
    if not re.search(r"\d", t):
        return None
    cut = max(t.rfind("."), t.rfind(","))
    frac = t[cut + 1:] if cut >= 0 and len(t) - cut - 1 in (1, 2) else ""
    whole = re.sub(r"\D", "", t[:cut] if frac else t) or "0"
    v = Decimal(f"{whole}.{frac or 0}")
    return -v if minus else v


def read_dates(values):
    parts = [[int(x) for x in re.findall(r"\d+", (v or "").translate(DIGITS))[:3]] for v in values]
    short = [p for p in parts if len(p) == 3 and p[0] < 1000]
    month_first = any(p[1] > 12 for p in short) and not any(p[0] > 12 for p in short)
    unsure = bool(short) and all(p[0] <= 12 and p[1] <= 12 for p in short)
    out = []
    for p in parts:
        try:
            y, m, d = p if p[0] >= 1000 else (p[2], p[0], p[1]) if month_first else (p[2], p[1], p[0])
            out.append(date(y + 2000 if y < 100 else y, m, d))
        except (ValueError, IndexError):
            out.append(None)
    return out, unsure


def merchant(text):
    words = [w for w in re.split(r"[^\w]+", text.lower()) if w and not re.search(r"\d", w)]
    return " ".join(words[:4])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    for k in NAMES:
        p.add_argument(f"--{k}")
    a = p.parse_args()
    data = rows(a.file)
    if not data:
        sys.exit("error: the file has no rows")
    head = list(data[0])
    col = {k: column(head, getattr(a, k), k) for k in NAMES}
    days, unsure = read_dates([r[col["date"]] for r in data])
    items = [(d, r[col["text"]] or "", number(r[col["amount"]])) for d, r in zip(days, data)]
    skipped = sum(d is None or v is None for d, _, v in items)
    items = [x for x in items if x[0] and x[2]]
    if any(v < 0 for _, _, v in items):
        items = [(d, t, -v) for d, t, v in items if v < 0]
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
            fits = sum(lo <= g <= hi for g in gaps)
            if len(hits) >= least and lo <= median(gaps) <= hi and fits >= 0.75 * len(gaps):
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
    print(f"{len(items)} charges read, {len(found)} repeat. Still running: {sum(f[0] for f in active):,.2f} a year\n")
    print("merchant | how often | last charge | a year | times | last date | note")
    for year, name, label, last, n, day, note in found:
        print(f"{name} | {label} | {last:,.2f} | {year:,.2f} | {n} | {day} | {note}")
    if unsure:
        print("\nnote: the dates could be day/month or month/day; read as day/month. Check one with the user.")
    if skipped:
        print(f"\nnote: {skipped} rows had no readable date or amount and were left out")


if __name__ == "__main__":
    try:
        main()
    except (UnicodeDecodeError, csv.Error):
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
