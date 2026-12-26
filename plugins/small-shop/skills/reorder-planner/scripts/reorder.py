#!/usr/bin/env python3
"""Reorder point and order quantity for each product, from past sales.

  python reorder.py sales.xlsx --stock stock.xlsx --lead-days 7 --cover-days 30 -o order.xlsx
  python reorder.py verkauf.csv --columns "date=Datum, product=Artikel, quantity=Menge" --lead-days 7

sales: date, product, quantity      stock: product, stock, and optionally on_order, lead_days
Reads Excel, OpenDocument and CSV files. Both tables can be sheets of one file: "shop.xlsx#Sales"
"""
import argparse
import math
import sys
from collections import defaultdict
from datetime import timedelta
from decimal import InvalidOperation
from pathlib import Path
from statistics import NormalDist, mean, pstdev

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from figures import dates, decimal_comma, number
from files import fields, save


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("sales")
    p.add_argument("--stock")
    p.add_argument("--lead-days", type=int, required=True)
    p.add_argument("--cover-days", type=int, default=30, help="how long an order should last")
    p.add_argument("--month-first", action="store_true", default=None, help="dates are month/day/year")
    p.add_argument("--columns", help='other column names in the files, such as "date=Datum, product=Artikel, quantity=Menge, stock=Bestand"')
    p.add_argument("-o", "--out", help="save the list as .xlsx or .csv")
    p.add_argument("--service", type=float, default=95, help="how often the stock should survive a delivery, in percent")
    a = p.parse_args()
    if a.lead_days < 1 or a.cover_days < 1 or not 50 <= a.service < 100:
        sys.exit("error: days must be at least 1, and service from 50 up to 99.9")
    only = lambda *names: ", ".join(x for x in (a.columns or "").replace(";", ",").split(",") if x.split("=")[0].strip() in names)
    same = {}
    name_of = lambda text: same.setdefault(" ".join(text.split()).casefold(), text)  # Tea and tea are one product
    sold = defaultdict(lambda: defaultdict(float))
    rows = fields(a.sales, ("date", "product", "quantity"), only("date", "product", "quantity"))
    comma = decimal_comma([r["quantity"] for _, r in rows], rows.mark)
    days, unclear = dates([r["date"] for _, r in rows], a.month_first)
    for (n, r), d in zip(rows, days):
        try:
            if not d:
                raise InvalidOperation
            sold[name_of(r["product"])][d] += float(number(r["quantity"], comma))
        except InvalidOperation:
            sys.exit(f"error: {a.sales} line {n}: cannot read the date {r['date']!r} or the quantity {r['quantity']!r}. Dates always work as 2026-12-26")
    stock = {}
    if a.stock:
        rows = fields(a.stock, ("product", "stock"), only("product", "stock", "on_order", "lead_days"))
        comma = decimal_comma([r["stock"] for _, r in rows], rows.mark)
        for n, r in rows:
            try:
                stock[name_of(r["product"])] = (float(number(r["stock"], comma)), float(number(r.get("on_order") or "0", comma)), int(r.get("lead_days") or a.lead_days))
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
    print(f"sales from {min(d for days in sold.values() for d in days)} to {end}; stock should survive a delivery {a.service:g} times out of 100\n")
    if unclear:
        print("note: the dates could be day/month or month/day; read as day/month. Check one with the user, and use --month-first if needed.\n")
    print("product | sold a day | in stock | days left | reorder at | order | note")
    saved = [["product", "sold a day", "in stock", "on the way", "days left", "reorder at", "order", "note"]]
    for left, name, note, rate, point, have, coming, order, lead in out:
        if rate is None:
            print(f"{name} | - | {have:g} | - | - | - | {note}")
            saved.append([name, None, have, None, None, None, None, note])
            continue
        flag = "ORDER NOW" if order and left <= lead else "order" if order else ""
        print(f"{name} | {rate:.2f} | {'?' if have is None else f'{have:g}'}{f' +{coming:g} coming' if coming else ''} | "
              f"{'?' if have is None else 'no sales' if left == math.inf else f'{left:.0f}'} | {point} | {order or '-'} | "
              f"{', '.join(x for x in (flag, note) if x)}")
        saved.append([name, round(rate, 2), have, coming or None, None if have is None or left == math.inf else round(left), point, order or None, ", ".join(x for x in (flag, note) if x)])
    if a.out:
        save(a.out, saved, "Order")
        print(f"\nsaved in {a.out}")


if __name__ == "__main__":
    main()
