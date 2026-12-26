#!/usr/bin/env python3
"""Write a new price list with changed and rounded prices.

  python update_prices.py prices.xlsx --change +8% --round 0.05 -o new.xlsx
  python update_prices.py prices.csv --change -15% --ending 0.99 --only "category=Shoes" -o sale.csv

Reads Excel, OpenDocument and CSV files. An Excel file keeps its colors, formulas and other sheets.
"""
import argparse
import re
import sys
import unicodedata
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_UP
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from figures import decimal_comma, number
from files import edit_excel, save, table

MODES = {"nearest": ROUND_HALF_UP, "up": ROUND_CEILING, "down": ROUND_FLOOR}
PRICE = re.compile(r"\d(?:[\d.,٫٬．，'’ \u00a0\u202f\u2009]*\d)?")


def price(text, comma):
    """The number in a price such as "€ 1.250,00", and where it stands. Two numbers in one cell are refused."""
    found = list(PRICE.finditer(text or ""))
    if len(found) != 1:
        raise InvalidOperation
    return number(text[found[0].start():], comma), found[0].span()


def thousands(text):
    """The sign between the thousands in 1,250 or 1'250.50 or 1,25,000, and whether India's groups of two are used."""
    m = re.search(r"\d([.,٬．，'’ \u00a0\u202f\u2009])(?:(\d\d)\1)?\d{3}(?!\d)", text)
    return (m[1], bool(m[2])) if m else ("", False)


def written(value, places, cell, comma, usual):
    """The new number, written the way the cell writes it: decimal sign, thousands and digits."""
    whole, _, part = f"{value:.{places}f}".partition(".")
    point = "٫" if "٫" in cell else "," if comma else "."
    old = PRICE.search(cell)[0]
    sign, pairs = thousands(old)
    if sign == point or not sign and len(re.split(rf"{re.escape(point)}(?=\d+$)", old)[0]) < 4:
        sign, pairs = usual
    if sign and sign != point:
        head, tail = whole[:-3], whole[-3:]
        size = 2 if pairs else 3
        whole = sign.join([*filter(None, (head[max(i - size, 0):i] for i in range(len(head) % size or size, len(head) + size, size))), tail]) if head else tail
    text = whole + (point + part if part else "")
    zero = next((ord(c) - int(c) for c in old if c.isdecimal() and not c.isascii()), None)
    return text.translate({48 + i: zero + i for i in range(10)}) if zero else text


def digits(cell, comma, mark):
    """How many digits stand after the decimal sign of a price."""
    if not mark and re.fullmatch(r"\d{1,3}\.\d{3}0", cell):  # an Excel number such as 1.234, see plain() in files.py
        return 3
    try:
        return max(-price(cell, comma)[0].as_tuple().exponent, 0)
    except InvalidOperation:
        return 0


def plain(text):
    try:
        return number(text)
    except InvalidOperation:
        raise argparse.ArgumentTypeError(f"{text!r} is not a number such as 0.05 or 500")


same_text = lambda a, b: unicodedata.normalize("NFC", a).strip().casefold() == unicodedata.normalize("NFC", b).strip().casefold()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("--change", required=True, help="+8%%, -15%% or an amount such as +500")
    p.add_argument("--round", type=plain, default=None, help="round to a multiple of this, such as 0.05 or 500")
    p.add_argument("--mode", choices=MODES, default="nearest")
    p.add_argument("--ending", type=plain, help="let prices end in this, such as 0.99")
    p.add_argument("--column", default="price")
    p.add_argument("--only", help='change only matching rows, such as "category=Shoes"')
    p.add_argument("--cost-column")
    p.add_argument("--min-margin", type=plain, default=Decimal(0), help="warn below this margin in percent of the price")
    p.add_argument("--decimal", choices=[".", ","], help="the sign before the cents, when 1.250 was read the wrong way")
    p.add_argument("-o", "--out", required=True)
    args = sys.argv[1:]
    if "--change" in args[:-1]:  # a value such as -15% would be read as an option
        i = args.index("--change")
        args[i:i + 2] = [f"--change={args[i + 1]}"]
    a = p.parse_args(args)
    m = re.fullmatch(r"([+-]?)(\d[\d.,']*)(%?)", re.sub(r"\s", "", a.change).replace("\u2212", "-").replace("٪", "%"))
    if not m or (a.ending is not None and not 0 <= a.ending < 1) or (a.round is not None and a.round <= 0):
        sys.exit("error: write the change like +8%, -15% or +500, the ending like 0.99, and round to a number above zero")
    step = plain(m[2]) * (-1 if m[1] == "-" else 1)
    rows = table(a.file, need=filter(None, (a.column, a.cost_column)))
    head, texts = rows.columns, lambda c: [r[c] for _, r in rows]
    for c in filter(None, (a.column, a.cost_column, a.only and a.only.split("=")[0])):
        if c not in head:
            sys.exit(f"error: no column {c!r}; the file has: {', '.join(head)}")
    comma = a.decimal == "," if a.decimal else decimal_comma(texts(a.column), rows.mark)
    usual = next((x for x in (thousands(PRICE.search(t)[0]) for t in texts(a.column) if PRICE.search(t)) if x[0] and x[0] != ("," if comma else ".")), ("", False))
    cost_comma = bool(a.cost_column) and decimal_comma(texts(a.cost_column), rows.mark)
    changed = same = 0
    low, unread, sample, growth, cells = [], [], [], Decimal(0), {}
    usual_places = max((digits(t, comma, rows.mark) for t in texts(a.column)), default=0)
    for n, row in rows:
        row["old_price"] = row[a.column]
        if a.only and not same_text(row[a.only.split("=")[0]], a.only.split("=", 1)[1]):
            continue
        try:
            old, (start, end) = price(row[a.column], comma)
        except InvalidOperation:
            unread.append(n)
            continue
        new = old * (100 + step) / 100 if m[3] else old + step
        places = usual_places
        if a.ending is not None:
            whole = (new - a.ending).to_integral_value(MODES[a.mode])
            new, places = max(whole, Decimal(0)) + a.ending, -a.ending.as_tuple().exponent
        elif a.round:
            new = (new / a.round).to_integral_value(MODES[a.mode]) * a.round
            places = max(-a.round.as_tuple().exponent, 0)
        new = max(new, Decimal(0)).quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP)
        if new == new.to_integral_value() and digits(row[a.column], comma, rows.mark) == 0 and a.ending is None and not a.round:
            new, places = new.to_integral_value(), 0  # 100 becomes 108, not 108.00
        row[a.column] = row[a.column][:start] + written(new, places, row[a.column], comma, usual) + row[a.column][end:]
        cells[n, head.index(a.column)] = new if re.fullmatch(r"\d+(\.\d+)?", row["old_price"]) else row[a.column]
        changed, same = changed + (new != old), same + (new == old)
        growth += (new - old) / old * 100 if old else 0
        name = next((str(v) for k, v in row.items() if k not in (a.column, "old_price") and v), f"line {n}")
        if len(sample) < 5 and new != old:
            sample.append(f"  {name}: {old:,f} -> {new:,f}")
        if a.cost_column:
            try:
                cost = price(row[a.cost_column], cost_comma)[0]
                if not new or (new - cost) / new * 100 < a.min_margin or new <= cost:
                    low.append(f"  {name}: costs {cost:,f}, now sells for {new:,f}")
            except InvalidOperation:
                unread.append(n)
    more = {n: Decimal(r["old_price"]) if re.fullmatch(r"\d+(\.\d+)?", r["old_price"]) else r["old_price"] for n, r in rows} if "old_price" not in head else {}
    if not edit_excel(a.file, a.out, cells, {**more, rows.top: "old_price"} if more else None):
        columns = [*head, *(["old_price"] if more else [])]
        exact = lambda v: Decimal(v) if str(a.out).lower().endswith(".xlsx") and re.fullmatch(r"(0|[1-9]\d*)(\.\d+)?", v) else v
        save(a.out, [columns, *([exact(r[c]) for c in columns] for _, r in rows)], "Prices", rows.mark)
    print(f"{changed} prices changed, {same} stayed the same after rounding, {len(rows) - changed - same} not touched")
    if changed + same:
        print(f"average change {growth / (changed + same):+.1f}%")
    print(*sample, sep="\n")
    if low:
        print(f"\nWARNING: {len(low)} prices are below a margin of {a.min_margin}%:")
        print(*low[:20], sep="\n")
    if unread:
        print(f"\nWARNING: no readable price or cost on these lines of the file: {', '.join(map(str, sorted(set(unread))[:20]))}")
    print(f"\nwritten to {a.out}")
    sys.exit(1 if low or unread else 0)


if __name__ == "__main__":
    main()
