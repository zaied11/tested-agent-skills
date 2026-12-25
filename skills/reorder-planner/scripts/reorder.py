#!/usr/bin/env python3
"""Reorder point and order quantity for each product, from past sales.

  python reorder.py sales.csv --stock stock.csv --lead-days 7 --cover-days 30

sales.csv: date (2026-12-26), product, quantity      stock.csv: product, stock, and optionally on_order, lead_days
"""
import argparse
import csv
import io
import math
import re
import sys
from decimal import Decimal, InvalidOperation
from collections import defaultdict
from datetime import date, timedelta
from statistics import NormalDist, mean, pstdev

sys.stdout.reconfigure(encoding="utf-8")


def table(f):
    """Rows of a CSV file. Semicolons and tabs work too, and a short row gets empty cells."""
    text = f.read()
    return csv.DictReader(io.StringIO(text, newline=""), delimiter=max(",;\t", key=text.split("\n", 1)[0].count), restval="")


def decimal_comma(values, mark):
    """Does this column write two and a half as 2,5? mark: what separates the columns."""
    values = [str(v or "") for v in values]
    return any(re.search(r"\d,\d\d?\D*$", v) for v in values) or mark == ";" and not any(re.search(r"\d\.\d\d?\D*$|^\D*0\.\d", v) for v in values)


def number(text, comma=False):
    """1,250.50 and 1.250,50 and ١٢٥٠ all work; comma decides the unclear case 1,250."""
    t = re.sub(r"[^\d.,-]", "", str(text or "").translate(str.maketrans("٠١٢٣٤٥٦٧٨٩٫٬", "0123456789.,")))
    signs = re.findall("[.,]", t)
    if len(set(signs)) == 2:
        point = signs[-1]
    elif len(signs) > 1:
        point = "." if signs[0] == "," else ","
    elif signs and not re.search(r"[.,]\d{3}$", t):
        point = signs[0]
    else:
        point = "," if comma else "."
    return Decimal(t.replace("." if point == "," else ",", "").replace(point, "."))


def day(text):
    """2026-12-26 or 26.12.2026. Dates with slashes are refused, because 03/04 can be March or April."""
    if m := re.fullmatch(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", text):
        return date(int(m[3]), int(m[2]), int(m[1]))
    return date.fromisoformat(text[:10])


def read(path, need):
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = table(f)
        rows = list(reader)
    if not rows or not set(need) <= set(rows[0]):
        sys.exit(f"error: {path} needs the columns {', '.join(need)}")
    return rows, decimal_comma([r[need[-1]] for r in rows], reader.reader.dialect.delimiter)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("sales")
    p.add_argument("--stock")
    p.add_argument("--lead-days", type=int, required=True)
    p.add_argument("--cover-days", type=int, default=30, help="how long an order should last")
    p.add_argument("--service", type=float, default=95, help="how often the stock should survive a delivery, in percent")
    a = p.parse_args()
    if a.lead_days < 1 or a.cover_days < 1 or not 50 <= a.service < 100:
        sys.exit("error: days must be at least 1, and service from 50 up to 99.9")
    sold = defaultdict(lambda: defaultdict(float))
    rows, comma = read(a.sales, ("date", "product", "quantity"))
    for n, r in enumerate(rows, 2):
        try:
            sold[r["product"].strip()][day(r["date"].strip())] += float(number(r["quantity"], comma))
        except (ValueError, InvalidOperation):
            sys.exit(f"error: {a.sales} line {n}: the date must look like 2026-12-26 or 26.12.2026, and the quantity must be a number")
    stock = {}
    if a.stock:
        rows, comma = read(a.stock, ("product", "stock"))
        for n, r in enumerate(rows, 2):
            try:
                stock[r["product"].strip()] = (float(number(r["stock"], comma)), float(number(r.get("on_order") or "0", comma)), int(r.get("lead_days") or a.lead_days))
            except (ValueError, InvalidOperation):
                sys.exit(f"error: {a.stock} line {n}: stock, on_order and lead_days must be numbers")
    end = max(d for days in sold.values() for d in days)
    out = []
    for name in sorted(set(sold) | set(stock)):
        days = sold.get(name, {})
        have, coming, lead = stock.get(name, (None, 0, a.lead_days))
        if not days:
            out.append((math.inf, name, "no sales in the file", None, None, have, 0, 0, 0))
            continue
        first = min(days)
        daily = [days.get(first + timedelta(i), 0.0) for i in range((end - first).days + 1)]
        rate = max(mean(daily), 0)
        spans = sorted(sum(daily[i:i + lead]) for i in range(len(daily) - lead + 1))
        if len(spans) >= 30:
            point = spans[min(math.ceil(a.service / 100 * len(spans)), len(spans)) - 1]
        else:
            point = rate * lead + NormalDist().inv_cdf(a.service / 100) * pstdev(daily) * math.sqrt(lead)
        point = math.ceil(max(point, rate * lead) - 1e-9)
        note = []
        if len(daily) < 14 or len(days) < 5:
            note.append("too little data")
        if len(daily) >= 56 and rate and mean(daily[-28:]) > 1.5 * mean(daily[:-28]) > 0:
            note.append("selling faster lately")
        if len(daily) >= 56 and rate and mean(daily[-28:]) < 0.5 * mean(daily[:-28]):
            note.append("selling slower lately")
        left = (have / rate if rate else math.inf) if have is not None else None
        order = 0
        if have is not None and have + coming <= point:
            order = max(math.ceil(point + rate * a.cover_days - have - coming - 1e-9), 0)
        out.append((left if left is not None else math.inf, name, ", ".join(note), rate, point, have, coming, order, lead))
    out.sort(key=lambda x: (not x[7], x[0], x[1]))
    print(f"sales up to {end}; stock should survive a delivery {a.service:g} times out of 100\n")
    print("product | sold a day | in stock | days left | reorder at | order | note")
    for left, name, note, rate, point, have, coming, order, lead in out:
        if rate is None:
            print(f"{name} | - | {have:g} | - | - | - | {note}")
            continue
        flag = "ORDER NOW" if order and left <= lead else "order" if order else ""
        print(f"{name} | {rate:.2f} | {'?' if have is None else f'{have:g}'}{f' +{coming:g} coming' if coming else ''} | "
              f"{'?' if have is None else 'no sales' if left == math.inf else f'{left:.0f}'} | {point} | {order or '-'} | "
              f"{', '.join(x for x in (flag, note) if x)}")


if __name__ == "__main__":
    try:
        main()
    except (UnicodeDecodeError, csv.Error):
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
