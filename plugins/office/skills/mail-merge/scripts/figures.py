"""Reads numbers and dates as people of any country write them. Used by the program beside it.

  number("1.250,50")       Decimal("1250.50"); unclear signs such as 1,250 are settled by decimal_comma(column)
  dates(["17/03/2027"])    ([date(2027, 3, 17)], unclear)
  clock("6:30 PM")         1110, the minutes after midnight
"""
import re
import unicodedata
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

MARKS = "".join(c for c in map(chr, range(0x300, 0x1E950)) if unicodedata.category(c)[0] == "M") + "\u200c\u200d"
WORD = re.compile(rf"[^\W\d_](?:[^\W\d_]|[{MARKS}])*")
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
    sure, open_, dotted = {}, {}, True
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
                dotted &= bool(re.match(r"\D*\d{1,2}\.\s?\d{1,2}\.\s?\d{4}(?!\d)", v))
    first, third = ({x[k] for x in open_.values()} for k in (0, 2))
    ways = {False: lambda a, b, c: (c, b, a), True: lambda a, b, c: (c, a, b)}
    unclear = False
    if max(third, default=0) < 100 and len(first) < 4 and len(first) < len(third):  # 26/12/05 in Japan, Korea and China
        way = lambda a, b, c: (a, b, c)
    else:
        if month_first is None and dotted:  # 06.01.2027: every country that writes points puts the day first
            month_first = False
        if month_first is None:
            fits = {k: [real(*f(*x)) for x in open_.values()] for k, f in ways.items()}
            good = [k for k, d in fits.items() if None not in d] or [min(fits, key=lambda k: fits[k].count(None))]
            tidy = [k for k in good if fits[k] in (sorted(fits[k]), sorted(fits[k], reverse=True))] if len(good) > 1 else good
            unclear = len(good) > 1 and len(tidy) != 1 and fits[False] != fits[True]
            month_first = (tidy if len(tidy) == 1 else good)[0]
        way = ways[month_first]
    sure.update({i: way(*x) for i, x in open_.items()})
    return [real(*sure[i]) if i in sure else None for i in range(len(values))], unclear


HALF = [("pm", r"p\s?\.?\s?m\b|[\s\d]م(?!\w)|مساء|下午|午後|晚上|오후|μ\.?μ|ch(?!\w)|عصر|शाम|बजे शाम"), ("am", r"a\s?\.?\s?m\b|[\s\d]ص(?!\w)|صباح|上午|午前|早上|오전|π\.?μ|sa(?!\w)|صبح|सुबह")]
CLOCK = re.compile(r"(?:(?:上午|下午|午前|午後|晚上|早上|오전|오후)\s*)?(?<![\d./:-])\d{1,2}\s*(?:[:：hH時时시]\s*(?:\d{1,2}(?:[:：]\d{2})?\s*[分분]?)?\s*(?:[ap]\s?\.?\s?m\b\.?|ص(?!\w)|م(?!\w)|صباحا?ً?|مساءً?|uhr|ч)?|\s*(?:[ap]\s?\.?\s?m\b\.?|uhr\b))(?!\s*[\d/])", re.I)


def clock(text):
    """Minutes after midnight of 18:30, 18.30, 18h30, 1830, 6:30 PM, 6pm, ٦:٣٠ م, 下午6:30 or 午後6時30分, or None. 24:00 is 1440."""
    t = unicodedata.normalize("NFKC", str(text or "")).casefold().strip()
    n = re.findall(r"\d+", t)
    if not n or len(n) > 3 or re.search(r"\d\s*[/-]\s*\d", t) or len(n) == 3 and not re.search("[:：h時时시]", t):  # 05/01/27 and 05.01.27 are dates
        return None
    if len(n) == 1 and len(n[0]) in (3, 4):
        n = [n[0][:-2], n[0][-2:]]
    hour, minute = int(n[0]), int(n[1]) if len(n) > 1 else 0
    half = next((k for k, form in HALF if re.search(form, " " + t)), None)
    if half and not 1 <= hour <= 12 and not (half == "pm" and 12 < hour < 24) or hour > 24 or minute > 59 or hour == 24 and minute or len(n[0]) > 2 or len(n) > 1 and len(n[1]) > 2:
        return None
    if half and hour <= 12:
        hour = hour % 12 + 12 * (half == "pm")
    return 60 * hour + minute


def apart(text):
    """("31/12/2027", "18:30") from "31/12/2027 18:30". The second part is empty when there is no time."""
    text = re.sub(r"(?<=\d)T(?=\d\d:)", " ", str(text or "").strip())
    found = list(CLOCK.finditer(text))
    if not found:
        return text, ""
    m = found[-1]
    return (text[:m.start()] + " " + text[m.end():]).strip(" ,"), m[0].strip()
