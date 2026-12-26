#!/usr/bin/env python3
"""Write a new price list with changed and rounded prices.

  python update_prices.py prices.csv --change +8% --round 0.05 -o new.csv
  python update_prices.py prices.csv --change -15% --ending 0.99 --only "category=Shoes" -o sale.csv
"""
import argparse
import csv
import io
import re
import sys
import unicodedata
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_UP

sys.stdout.reconfigure(encoding="utf-8")
MODES = {"nearest": ROUND_HALF_UP, "up": ROUND_CEILING, "down": ROUND_FLOOR}


SIGNS = str.maketrans({"٫": ".", "٬": "'", "．": ".", "，": ",", "،": ",", "⹁": ",", "’": "'", "´": "'", "\u00a0": " ", "\u202f": " ", "\u2009": " ", "−": "-", "–": "-", "—": "-"})
FIGURE = re.compile(r"(?:^|(?<=[\s(+$€£¥₹-]))[.,]\d+|\d(?:.*\d)?", re.S)
SHORT = re.compile(r"\s*(?:[万萬만億亿억千천]|(?:k|tsd|mil|mio|mln|million|thousand|lakh|lac|crore|bin|milyon|ribu|rb|juta|jt|тыс|млн|nghìn|ngàn|triệu|ألف|مليون|هزار|میلیون|हज़ार|लाख|करोड़|হাজার|লাখ|কোটি|พัน|หมื่น|แสน|ล้าน)(?![^\W\d_]))", re.I)
MILS = re.compile(r"KWD|BHD|OMR|JOD|TND|LYD|\b(?:[KB]D|DT)\b|د\.? ?[كبأاتل]|ر\.? ?ع", re.I)  # currencies with three decimals
UNIT = re.compile(r"%|(?<![^\W\d_])(?:k?g|kilo\w*|l|lit\w*|t|k?m|cm|mm|oz|lb|кг|г|л)(?![^\W\d_])", re.I)


def decimal_comma(values, mark):
    """Does this column write two and a half as 2,5? mark: what separates the columns."""
    votes, open_, small, large = [], [], 0, 0
    for v in (str(x or "").translate(SIGNS) for x in values):
        m = FIGURE.search(v)
        t, rest = (re.sub(r"[ ']", "", m[0]), v[:m.start()] + " " + v[m.end():]) if m else ("", "")
        signs = re.findall("[.,]", t)
        if not signs:
            small, large = small + (0 < len(t) < 4), large + (len(t) > 3)
        elif len(set(signs)) == 2 or len(signs) == 1 and (re.match(r"0*[.,]", t) or not re.search(r"[.,]\d{3}$", t)):
            votes.append(signs[-1])
        elif len(signs) == 1 and MILS.search(rest):
            votes.append(signs[0])
        elif len(signs) > 1 or re.search(r"[^\s\d.,:;()'+\u061c\u200e\u200f-]", rest) and not UNIT.search(rest):  # money like $1,250
            votes.append("," if signs[0] == "." else ".")
        else:
            open_.append(signs[0])
    if not votes and open_ and small and not large:  # 1.200 next to 900: the sign marks thousands
        votes = ["," if open_[0] == "." else "."]
    return votes.count(",") > votes.count(".") if votes else mark == ";"


def number(text, comma=False):
    """1,250.50 and 1.250,50 and 1'250.50 and 1,25,000 and १२५० and Rs. 500 and 80.- all work; comma decides the unclear case 1,250."""
    t = str("" if text is None else text).translate(SIGNS)
    m = FIGURE.search(t)
    if not m or SHORT.match(t, m.end()):
        raise InvalidOperation
    before, after, t = t[:m.start()], t[m.end():], re.sub(r"(?<=\d)[ '](?=\d{3}(?!\d))", "", m[0])
    signs = re.findall("[.,]", t)
    if re.search(r"[^\d.,]", t) or len(signs) > 1 and signs[0] == signs[-1] and not re.search(r"[.,]\d{3}$", t):
        raise InvalidOperation
    if len(set(signs)) == 2 or re.match(r"0*[.,]", t):
        point = signs[-1]
    elif len(signs) > 1:
        point = "." if signs[0] == "," else ","
    elif signs and not re.search(r"[.,]\d{3}$", t):
        point = signs[0]
    else:
        point = "," if comma else "."
    minus = re.search(r"-[^\w-]*$|^\s*-", before) or re.match(r"\s*-\s*$", after)
    return Decimal(("-" if minus else "") + t.replace("." if point == "," else ",", "").replace(point, "."))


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
    raw = open(a.file, encoding="utf-8-sig", newline="").read()
    delim = max(",;\t", key=raw.split("\n", 1)[0].count)
    rows = list(csv.DictReader(io.StringIO(raw, newline=""), delimiter=delim))
    head = list(rows[0]) if rows else []
    for c in filter(None, (a.column, a.cost_column, a.only and a.only.split("=")[0])):
        if c not in head:
            sys.exit(f"error: no column {c!r}; the file has: {', '.join(map(str, head))}")
    comma = a.decimal == "," if a.decimal else decimal_comma([r[a.column] for r in rows], delim)
    usual = next((x for x in (thousands(PRICE.search(r[a.column] or "")[0]) for r in rows if PRICE.search(r[a.column] or "")) if x[0] and x[0] != ("," if comma else ".")), ("", False))
    cost_comma = bool(a.cost_column) and decimal_comma([r[a.cost_column] for r in rows], delim)
    changed = same = 0
    low, unread, sample, growth = [], [], [], Decimal(0)
    for n, row in enumerate(rows, 2):
        row["old_price"] = row[a.column]
        if a.only and not same_text(row[a.only.split("=")[0]] or "", a.only.split("=", 1)[1]):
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
        row[a.column] = row[a.column][:start] + written(new, places, row[a.column], comma, usual) + row[a.column][end:]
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
