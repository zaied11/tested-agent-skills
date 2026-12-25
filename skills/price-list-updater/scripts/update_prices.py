#!/usr/bin/env python3
"""Write a new price list with changed and rounded prices.

  python update_prices.py prices.csv --change +8% --round 250 -o new.csv
  python update_prices.py prices.csv --change -15% --ending 0.99 --only "category=Shoes" -o sale.csv
"""
import argparse
import csv
import io
import re
import sys
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_UP

sys.stdout.reconfigure(encoding="utf-8")
MODES = {"nearest": ROUND_HALF_UP, "up": ROUND_CEILING, "down": ROUND_FLOOR}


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


DIGITS = "0-9٠-٩"
PRICE = re.compile(rf"[{DIGITS}](?:[{DIGITS}.,٫٬ \u00a0\u202f]*[{DIGITS}])?")


def price(text, comma):
    """The number in a price such as "€ 1.250,00", and where it stands. Two numbers in one cell are refused."""
    found = list(PRICE.finditer(text or ""))
    if len(found) != 1:
        raise InvalidOperation
    return number(found[0][0], comma), found[0].span()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("--change", required=True, help="+8%%, -15%% or an amount such as +500")
    p.add_argument("--round", type=Decimal, default=None, help="round to a multiple of this, such as 250 or 0.05")
    p.add_argument("--mode", choices=MODES, default="nearest")
    p.add_argument("--ending", type=Decimal, help="let prices end in this, such as 0.99")
    p.add_argument("--column", default="price")
    p.add_argument("--only", help='change only matching rows, such as "category=Shoes"')
    p.add_argument("--cost-column")
    p.add_argument("--min-margin", type=Decimal, default=Decimal(0), help="warn below this margin in percent of the price")
    p.add_argument("-o", "--out", required=True)
    args = sys.argv[1:]
    if "--change" in args[:-1]:  # a value such as -15% would be read as an option
        i = args.index("--change")
        args[i:i + 2] = [f"--change={args[i + 1]}"]
    a = p.parse_args(args)
    m = re.fullmatch(r"([+-]?)(\d+(?:\.\d+)?)(%?)", a.change.replace(" ", ""))
    if not m or (a.ending is not None and not 0 <= a.ending < 1) or (a.round is not None and a.round <= 0):
        sys.exit("error: write the change like +8%, -15% or +500, the ending like 0.99, and round to a number above zero")
    step = Decimal(m[2]) * (-1 if m[1] == "-" else 1)
    raw = open(a.file, encoding="utf-8-sig", newline="").read()
    delim = max(",;\t", key=raw.split("\n", 1)[0].count)
    rows = list(csv.DictReader(io.StringIO(raw, newline=""), delimiter=delim))
    head = list(rows[0]) if rows else []
    for c in filter(None, (a.column, a.cost_column, a.only and a.only.split("=")[0])):
        if c not in head:
            sys.exit(f"error: no column {c!r}; the file has: {', '.join(map(str, head))}")
    comma = decimal_comma([r[a.column] for r in rows], delim)
    cost_comma = bool(a.cost_column) and decimal_comma([r[a.cost_column] for r in rows], delim)
    changed = same = 0
    low, unread, sample, growth = [], [], [], Decimal(0)
    for n, row in enumerate(rows, 2):
        row["old_price"] = row[a.column]
        if a.only and (row[a.only.split("=")[0]] or "").strip().lower() != a.only.split("=", 1)[1].strip().lower():
            continue
        try:
            old, (start, end) = price(row[a.column], comma)
        except InvalidOperation:
            unread.append(n)
            continue
        new = old * (100 + step) / 100 if m[3] else old + step
        places = max(-old.as_tuple().exponent, 0)
        if a.ending is not None:
            whole = (new - a.ending).to_integral_value(MODES[a.mode])
            new, places = max(whole, Decimal(0)) + a.ending, -a.ending.as_tuple().exponent
        elif a.round:
            new = (new / a.round).to_integral_value(MODES[a.mode]) * a.round
            places = max(-a.round.as_tuple().exponent, 0)
        new = max(new, Decimal(0)).quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP)
        written = f"{new:f}".replace(".", ",") if comma else f"{new:f}"
        row[a.column] = row[a.column][:start] + written + row[a.column][end:]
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
    with open(a.out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, [*head, "old_price"] if "old_price" not in head else head, delimiter=delim, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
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
    try:
        main()
    except (UnicodeDecodeError, csv.Error):
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
