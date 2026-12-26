#!/usr/bin/env python3
"""Reorder point and order quantity for each product, from past sales.

  python reorder.py sales.csv --stock stock.csv --lead-days 7 --cover-days 30

sales.csv: date, product, quantity      stock.csv: product, stock, and optionally on_order, lead_days
"""
import argparse
import csv
import io
import math
import re
import sys
import unicodedata
from decimal import Decimal, InvalidOperation
from collections import defaultdict
from datetime import date, timedelta
from statistics import NormalDist, mean, pstdev

sys.stdout.reconfigure(encoding="utf-8")
MARKS = "".join(c for c in map(chr, range(0x300, 0x1E950)) if unicodedata.category(c)[0] == "M") + "\u200c\u200d"
WORD = re.compile(rf"[^\W\d_](?:[^\W\d_]|[{MARKS}])*")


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


MONTHS = [  # how the names of the twelve months begin in 40 languages; the longest match counts
    "ene gen ian jaa jan jän led oca sau sty tam ιαν січ янв яну јан ינו جان جنو ينا ژان जन জান มกร มค",
    "feb fev fév hel lut peb vas vee úno şub φεβ лют феб фев פבר شبا فبر فرو فور فيف फ़र ফেব กพ กุม",
    "bře kov maal maar mac mar mrt már mär μάρ μαρ бер мар מרץ آذا مار मार মার มีค มีน",
    "abr apr avr bal dab dub huh kwi nis ápr απρ апр кві אפר آور أبر أفر اپر نيس अप् এপ্ เมย เมษ",
    "geg kvě mag mai maj may mei máj tou μάι μαι май мая мај тра מאי أيا ايا مئی ماي مه मई মে พค พฤษ",
    "bir cze giu haz lipa lipn hun iun juin jun juun jún jūn kesä červen červn čvn ιουν ιούν июн чер юни јун יונ جوا جون حزي يون ژوئن जून জুন มิถ มิย",
    "hei hul iul juil jul juul júl jūl lie lip lug srpa srpnj tem červenc červene čvc ιουλ ιούλ июл лип юли јул יול تمو جول جوي يول ژوئی जुल জুল กค กรก",
    "ag aoû aug avg ağu dag elo ogo rugp sie srp αυγ αύγ авг серп אוג آب أغس أوت اوت اگس غشت अग আগ สค สิง",
    "eyl rugs sep set syy szep wrz zář σεπ вер сен сеп ספט أيل ايل سبت ستم سپت شتن सित সেপ กย กัน",
    "doc eki lok oct okt ott out paź spa říj οκτ жов окт אוק أكت اکت अक् অক্ ตค ตุล",
    "kas lap lis marr nob noi nov νοέ νοε лис нов ное ноя נוב نوا نوف نوم نون नव নভে พย พฤศ",
    "ara dec des det dez dic dis déc gru jou pro δεκ гру дек дец דצמ دجن دسا دسم ديس दिस ডিস ธค ธัน"]
ERAS = {"令和": 2018, "平成": 1988, "民國": 1911, "民国": 1911, "R": 2018, "H": 1988}


def month(text):
    """The month a date names in letters, or None. A word between two numbers comes first: "mar 5 ene 2026" starts with a weekday."""
    t = re.sub(r"[.'’॰׳]", "", unicodedata.normalize("NFC", text)).casefold()
    for name, same in (("كانون الثاني", "يناير"), ("كانون الأول", "ديسمبر"), ("تشرين الأول", "أكتوبر"), ("تشرين الثاني", "نوفمبر")):
        t = t.replace(name, same)
    spots = [m.span() for m in re.finditer(r"\d+", t)] or [(0, 0)]
    near = lambda m: (not spots[0][1] <= m.start() < spots[-1][0], min(min(abs(m.start() - b), abs(a - m.end())) for a, b in spots))
    words = sorted((m for m in WORD.finditer(t) if near(m)[1] < 7), key=near)
    for w in (m[0].lstrip("ב") for m in words):
        hit = max(((len(p), n) for n, names in enumerate(MONTHS, 1) for p in names.split() if w.startswith(p)), default=None)
        if hit:
            return hit[1]


def real(y, m, d):
    """The date, with the years of Thailand and Iran turned into ours. None when it does not exist."""
    try:
        if 1300 <= y <= 1430:  # Solar Hijri: six months of 31 days, then months of 30
            n = y + 1595
            return date(622, 3, 22) + timedelta(365 * n + n // 33 * 8 + (n % 33 + 3) // 4 + d + (31 * (m - 1) if m < 7 else 30 * (m - 7) + 186) - 582929) if 1 <= m <= 12 and 1 <= d <= 31 else None
        return date(y - 543 if 2400 <= y <= 2700 else y + 2000 if y < 100 else y, m, d)
    except ValueError:
        return None


def dates(values, month_first=None):
    """(dates, unclear) of a column from any country. unclear: day and month could be swapped, and nothing in the column settles it."""
    sure, open_ = {}, {}
    for i, v in enumerate(str(v or "").strip() for v in values):
        g = re.findall(r"\d+", v)
        n, name = [int(x) for x in g], month(v)
        era = next((e for k, e in ERAS.items() if re.match(rf"{k}\s?\d", v)), 1911 if n and 100 <= n[0] < 200 and len(n) > 2 else 0)
        if g and len(g[0]) == 8:
            a, b = int(g[0][:4]), int(g[0][4:])
            sure[i] = (a, b // 100, b % 100) if 1300 <= a <= 2700 and b < 1232 else (b, a % 100, a // 100)
        elif name and len(n) > 1:
            sure[i] = (n[0], name, n[1]) if n[0] > 31 else (n[1], name, n[0])
        elif len(n) > 2:
            if era or n[0] > 999:
                sure[i] = (n[0] + era, n[1], n[2])
            else:
                open_[i] = n[:3]
    first, third = ({x[k] for x in open_.values()} for k in (0, 2))
    ways = {False: lambda a, b, c: (c, b, a), True: lambda a, b, c: (c, a, b)}
    unclear = False
    if max(third, default=0) < 100 and len(first) < 4 and len(first) < len(third):  # 26/12/05 in Japan, Korea and China
        way = lambda a, b, c: (a, b, c)
    else:
        if month_first is None:
            fits = {k: [real(*f(*x)) for x in open_.values()] for k, f in ways.items()}
            good = [k for k, d in fits.items() if None not in d] or [min(fits, key=lambda k: fits[k].count(None))]
            tidy = [k for k in good if fits[k] in (sorted(fits[k]), sorted(fits[k], reverse=True))] if len(good) > 1 else good
            unclear = len(good) > 1 and len(tidy) != 1 and fits[False] != fits[True]
            month_first = (tidy if len(tidy) == 1 else good)[0]
        way = ways[month_first]
    sure.update({i: way(*x) for i, x in open_.items()})
    return [real(*sure[i]) if i in sure else None for i in range(len(values))], unclear


def read(path, need):
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = table(f)
        rows = list(reader)
    if not rows or not set(need) <= set(rows[0]):
        sys.exit(f"error: {path} needs the columns {', '.join(need)}. It has: {', '.join(map(str, rows[0])) if rows else 'no rows'}")
    return rows, decimal_comma([r[need[-1]] for r in rows], reader.reader.dialect.delimiter)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("sales")
    p.add_argument("--stock")
    p.add_argument("--lead-days", type=int, required=True)
    p.add_argument("--cover-days", type=int, default=30, help="how long an order should last")
    p.add_argument("--month-first", action="store_true", default=None, help="dates are month/day/year")
    p.add_argument("--service", type=float, default=95, help="how often the stock should survive a delivery, in percent")
    a = p.parse_args()
    if a.lead_days < 1 or a.cover_days < 1 or not 50 <= a.service < 100:
        sys.exit("error: days must be at least 1, and service from 50 up to 99.9")
    sold = defaultdict(lambda: defaultdict(float))
    rows, comma = read(a.sales, ("date", "product", "quantity"))
    days, unclear = dates([r["date"] for r in rows], a.month_first)
    for n, (r, d) in enumerate(zip(rows, days), 2):
        try:
            if not d:
                raise InvalidOperation
            sold[r["product"].strip()][d] += float(number(r["quantity"], comma))
        except InvalidOperation:
            sys.exit(f"error: {a.sales} line {n}: cannot read the date {r['date']!r} or the quantity {r['quantity']!r}. Dates always work as 2026-12-26")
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
    print(f"sales from {min(d for days in sold.values() for d in days)} to {end}; stock should survive a delivery {a.service:g} times out of 100\n")
    if unclear:
        print("note: the dates could be day/month or month/day; read as day/month. Check one with the user, and use --month-first if needed.\n")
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
