#!/usr/bin/env python3
"""Recalculate an invoice and say where it goes wrong.

  python invoice_check.py lines.csv --tax 15 --subtotal 200.00 --tax-amount 30.00 --total 230.00
  python invoice_check.py lines.csv --tax 9+9 --total 236.00        two taxes, as in India or Canada

Columns: description, qty, unit_price, and optionally discount (5.00 or 10%), tax (rate of the line, or 9+9), line_total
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


def plain(text):
    try:
        return number(text)
    except InvalidOperation:
        raise argparse.ArgumentTypeError(f"{text!r} is not a number such as 1250.50")


def rates(text):
    """The tax rates in "19" or "9+9" or "5% + 9.975%"."""
    return tuple(plain(x) for x in re.split(r"\+", text) if x.strip()) or (Decimal(0),)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("--tax", type=rates, default=(Decimal(0),), help="tax rate in percent for lines without their own; 9+9 for two taxes that are rounded separately")
    p.add_argument("--tax-included", action="store_true", help="the prices already contain the tax")
    p.add_argument("--discount", type=plain, default=Decimal(0), help="discount on the whole invoice, before tax")
    p.add_argument("--subtotal", type=plain)
    p.add_argument("--tax-amount", type=plain)
    p.add_argument("--total", type=plain)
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
            net, rate = r(gross - cut), rates(get("tax")) if get("tax") else a.tax
            said = number(get("line_total"), money_comma) if get("line_total") else None
        except (InvalidOperation, argparse.ArgumentTypeError):
            sys.exit(f"error: line {n} of the file: cannot read qty, unit_price, discount, tax or line_total")
        name = get("description") or f"line {n - 1}"
        if said is not None and said != net:
            problems.append(f"{name}: {get('qty')} x {get('unit_price')} is {money(net)}, the invoice says {money(said)} ({money(said - net)} difference)")
        lines.append((name, net, said, rate))
        by_rate[rate] += net
    if not lines:
        sys.exit("error: no lines in the file")
    subtotal = sum(x[1] for x in lines)
    if a.discount and len(by_rate) > 1:
        sys.exit("error: with several tax rates, put the discount on the lines")
    nets = {rate: v - a.discount for rate, v in by_rate.items()}
    taxes = lambda v, rate: sum(r(v * x / (100 + sum(rate) if a.tax_included else 100)) for x in rate)  # each tax is rounded by itself
    at_end = sum(taxes(v, rate) for rate, v in nets.items())
    one = next(iter(by_rate)) if len(by_rate) == 1 else None
    per_line = at_end if a.discount else sum(taxes(net, rate) for _, net, _, rate in lines)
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
            if one and a.tax_amount == taxes(subtotal, one) and a.discount:
                hint = "; the tax was taken before the discount"
            elif one and base and abs(d) > cent:
                hint = f"; that would be a rate of {a.tax_amount / (base - (a.tax_amount if a.tax_included else 0)) * 100:.2f}%"
            problems.append(f"tax: should be {money(at_end)}, the invoice says {money(a.tax_amount)} ({money(d)} difference{hint})")
    coin = None
    if a.total is not None and a.total not in (total(at_end), total(per_line)):
        off = min((a.total - total(at_end), a.total - total(per_line)), key=abs)
        coin = next((c for c in map(Decimal, ("1", "0.5", "0.1", "0.05") if a.decimals else ("10", "5")) if not a.total % c and abs(off) <= c / 2), None)
    if coin:
        pass
    elif a.total is not None and a.total not in (total(at_end), total(per_line)):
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
    if coin:
        print(f"note: the exact total is {money(total(at_end))}. {money(a.total)} is that sum rounded to a multiple of {coin}, which is usual in some countries, such as India or Switzerland. The invoice should say so.")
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
