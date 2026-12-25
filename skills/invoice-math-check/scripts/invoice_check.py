#!/usr/bin/env python3
"""Recalculate an invoice and say where it goes wrong.

  python invoice_check.py lines.csv --tax 15 --subtotal 200.00 --tax-amount 30.00 --total 230.00

Columns: description, qty, unit_price, and optionally discount (5.00 or 10%), tax (rate of the line), line_total
"""
import argparse
import csv
import io
import re
import sys
from collections import defaultdict
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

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


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("--tax", type=number, default=Decimal(0), help="tax rate in percent for lines without their own")
    p.add_argument("--tax-included", action="store_true", help="the prices already contain the tax")
    p.add_argument("--discount", type=number, default=Decimal(0), help="discount on the whole invoice, before tax")
    p.add_argument("--subtotal", type=number)
    p.add_argument("--tax-amount", type=number)
    p.add_argument("--total", type=number)
    p.add_argument("--decimals", type=int, default=2)
    a = p.parse_args()
    cent = Decimal(1).scaleb(-a.decimals)
    r = lambda v: v.quantize(cent, ROUND_HALF_UP)
    money = lambda v: f"{v:,.{a.decimals}f}"
    problems, lines, by_rate = [], [], defaultdict(Decimal)
    with open(a.file, encoding="utf-8-sig", newline="") as f:
        reader = table(f)
        rows = [(n, x) for n, x in enumerate(reader, 2) if any((v or "").strip() for v in x.values() if isinstance(v, str))]
    mark = reader.reader.dialect.delimiter
    money_comma = decimal_comma([x.get(k) for _, x in rows for k in ("unit_price", "line_total", "discount") if x.get(k)], mark)
    count_comma = decimal_comma([x.get("qty") for _, x in rows], mark)
    for n, row in rows:
        get = lambda k: (row.get(k) or "").strip()
        try:
            gross = number(get("qty"), count_comma) * number(get("unit_price"), money_comma)
            cut = get("discount")
            cut = gross * number(cut) / 100 if "%" in cut else number(cut, money_comma) if cut else 0
            net, rate = r(gross - cut), number(get("tax")) if get("tax") else a.tax
            said = number(get("line_total"), money_comma) if get("line_total") else None
        except InvalidOperation:
            sys.exit(f"error: line {n} of the file: cannot read qty, unit_price, discount, tax or line_total")
        name = get("description") or f"line {n - 1}"
        if said is not None and said != net:
            problems.append(f"{name}: {get('qty')} x {get('unit_price')} is {money(net)}, the invoice says {money(said)} ({money(said - net)} difference)")
        lines.append((name, net, said))
        by_rate[rate] += net
    if not lines:
        sys.exit("error: no lines in the file")
    subtotal = sum(x[1] for x in lines)
    if a.discount and len(by_rate) > 1:
        sys.exit("error: with several tax rates, put the discount on the lines")
    nets = {rate: v - a.discount for rate, v in by_rate.items()}
    part = (lambda v, rate: v * rate / (100 + rate)) if a.tax_included else (lambda v, rate: v * rate / 100)
    at_end = sum(r(part(v, rate)) for rate, v in nets.items())
    one = next(iter(by_rate)) if len(by_rate) == 1 else None
    per_line = at_end
    if not a.discount:
        per_line = sum(r(part(net, one if one is not None else number(x["tax"]) if (x.get("tax") or "").strip() else a.tax))
                       for (_, net, _), (_, x) in zip(lines, rows))
    base = sum(nets.values())
    total = lambda tax: base if a.tax_included else base + tax
    print(f"{len(lines)} lines\nsubtotal   {money(subtotal)}")
    if a.discount:
        print(f"discount   {money(a.discount)}")
    print(f"tax        {money(at_end)}" + (f"  ({money(per_line)} when rounded on every line)" if per_line != at_end else ""))
    print(f"total      {money(total(at_end))}\n")
    if a.subtotal is not None and a.subtotal != subtotal:
        d = a.subtotal - subtotal
        hint = next((f"; that is exactly the line '{x[0]}'" for x in lines if abs(d) == x[1]), "")
        if not hint and sum(x[2] if x[2] is not None else x[1] for x in lines) == a.subtotal:
            hint = "; it adds up the wrong line totals"
        problems.append(f"subtotal: should be {money(subtotal)}, the invoice says {money(a.subtotal)} ({money(d)} difference{hint})")
    rounding = False
    if a.tax_amount is not None and a.tax_amount != at_end:
        if a.tax_amount == per_line:
            rounding = True
        else:
            d, hint = a.tax_amount - at_end, ""
            if one and a.tax_amount == r(part(subtotal, one)) and a.discount:
                hint = "; the tax was taken before the discount"
            elif one and base and abs(d) > cent:
                hint = f"; that would be a rate of {a.tax_amount / (base - (a.tax_amount if a.tax_included else 0)) * 100:.2f}%"
            problems.append(f"tax: should be {money(at_end)}, the invoice says {money(a.tax_amount)} ({money(d)} difference{hint})")
    if a.total is not None and a.total not in (total(at_end), total(per_line)):
        d, hint = a.total - total(at_end), ""
        printed = (a.subtotal if a.subtotal is not None else subtotal) - a.discount + (0 if a.tax_included else a.tax_amount if a.tax_amount is not None else at_end)
        if a.total == printed:
            hint = "; it follows from the wrong number above"
        elif abs(d) == at_end:
            hint = "; the tax was left out or added twice"
        elif d % 9 == 0 or (d / cent) % 9 == 0:
            hint = "; two digits may be swapped"
        problems.append(f"total: should be {money(total(at_end))}, the invoice says {money(a.total)} ({money(d)} difference{hint})")
    elif a.total is not None and a.total != total(at_end):
        rounding = True
    for x in problems:
        print(f"WRONG  {x}")
    if rounding:
        print("note: the tax was rounded on every line. That is common and not a mistake.")
    if not problems:
        print("The printed numbers are right." if None not in (a.total,) else "Every line is right. Add --total to check the total.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    try:
        main()
    except (UnicodeDecodeError, csv.Error):
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
