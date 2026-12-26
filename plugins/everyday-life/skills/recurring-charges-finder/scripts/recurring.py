#!/usr/bin/env python3
"""List the charges that repeat in a bank or card statement from any country.

  python recurring.py statement.csv
  python recurring.py statement.csv --date Datum --text Zweck --amount Betrag
"""
import argparse
import csv
import io
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from statistics import median

sys.stdout.reconfigure(encoding="utf-8")
CADENCE = [("weekly", 6, 8, 52, 3), ("monthly", 26, 35, 12, 3), ("quarterly", 85, 97, 4, 3), ("yearly", 350, 380, 1, 2)]
NAMES = {  # column names in many languages; the first one that fits wins
    "date": "date datum buchungstag buchung valuta fecha data дата tarih tanggal päivä pvm dato dátum dată ημερομηνία ngày วันที่ วันเดือนปี दिनांक तारीख तिथि তারিখ تاريخ تاریخ תאריך 日付 日期 交易日 取引日 利用日 날짜 거래일 이용일 일자 tarehe petsa",
    "text": "merchant payee beneficiary empfänger begünstigter beguenstigter verwendungszweck zweck narration particulars description descripción descripcion concepto libellé libelle descrizione causale descrição descricao histórico historico "
            "omschrijving beschreibung opis описание назначение опис призначення açıklama aciklama keterangan uraian beskrivning beskrivelse selite saaja popis leírás közlemény descriere περιγραφή αιτιολογία nội_dung mô_tả diễn_giải "
            "说明 說明 摘要 描述 商户 商戶 内容 利用店名 적요 가맹점 내용 รายละเอียด รายการ विवरण বিবরণ البيان بيان الوصف التفاصيل شرح توضیحات תיאור פרטים maelezo details memo text buchungstext tekst name naam",
    "out": "debit withdrawal paid_out money_out outflow debits lastschrift belastung ausgang soll debet retrait débit cargo cargos débito saída saida retiro uscite addebito расход списание витрата çıkış borç uttag utgift výdaj terhelés 支出 出金 お支払 支払 출금 지출 ถอน หัก नामे निकासी উত্তোলন مدين سحب برداشت בחובה חובה",
    "amount": "amount betrag umsatz importe monto montant importo valor montante bedrag kwota сумма сума tutar jumlah nominal belopp beløb beløp määrä summa částka castka összeg suma ποσό số_tiền 金额 金額 금액 จำนวนเงิน राशि পরিমাণ المبلغ مبلغ القيمة סכום kiasi halaga amt value",
}
OUT = set("debit debits dr d s soll af out débit débito debe cargo расход списание дебет 支出 出金 출금 지출 مدين חובה ut withdrawal".split())
IN = set("credit credits cr c h haben bij in crédit crédito haber abono приход зачисление кредит 收入 入金 입금 수입 دائن זכות deposit".split())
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


OLD = [  # encodings of older programs: the letters outside ASCII in each language, the frequent ones first; earlier lines win a tie
    ("cp1252", "éàèêçùîôûëïâœ’«»°"), ("cp1252", "óáíéñúü¿¡’"), ("cp1252", "äüöß„“”–€"), ("cp1252", "ãçáéíóêõúâàô"), ("cp1252", "èàòùìéîº’"), ("cp1252", "åäöé"), ("cp1252", "øåæéö"), ("cp1252", "éàóèíçòúüï·’"),
    ("cp1254", "ıüşğçöİâîû"), ("cp1250", "ąłężśóćńź„”"), ("cp1250", "áíěéřčžšýůúťňóď„“"), ("cp1250", "éáöóőüíúűä„”"), ("cp1250", "ăîâşţéöüá„”"), ("cp1250", "čšžćđ"), ("cp1250", "áíčéšžúýľťôóňäďŕĺ"),
    ("cp1257", "ėšįųūžčąę„“"), ("cp1257", "āīēūšņļžčķģõ"), ("cp1257", "äõüöšž"), ("cp1252", "áíðéþöóæúý"),
    ("cp1251", "оеаинтсрвлкмдпуяыьгзбчйхжшюцщэфъё«»№–"), ("cp1251", "оаинвіертслкумдпзябьгйчїхцжєшюґщф«»№–"), ("cp1251", "аеоитнсрвлкдпмузгябъчцжйшхщюфь„“№–"), ("cp1251", "аоиенрсјтукдвлмпзбгчшцњхжћђљџф„“–"),
    ("cp1253", "αοιετσνηυρπκμλςάίόγέήδχώωύθφβξζψ«»΄"), ("cp1255", "יוהלארתבמשנדקחםפעגטסכןזךצףץ־’"), ("cp1256", "اليونمرتبهةدسعفأكقحجىشصطذخضإءزغئثظآؤ،؛؟ـًٌٍَُِّْ"),
    ("cp1256", "ایرندومهتبسشکلعزپگحخفقجآچطغصضذثئژظءأؤ،؛؟"), ("cp874", "านรเกอทงม่้ีัิสยลดวปคะบหตแขไชพใจ์ูุำธษณโซผภฟศญถฉฐฎฏฒฝฆฌฤๆฯฮ"),
    ("koi8-r", "оеаинтсрвлкмдпуяыьгзбчйхжшюцщэфъё"), ("cp866", "оеаинтсрвлкмдпуяыьгзбчйхжшюцщэфъё"), ("mac-roman", "éèàçêäüößôñáíóùûâîëïœãõåøæ’“”«»°"), ("cp850", "éèàçêäüößôñáíóùûâîëïãõåøæ«»°")]
ASIA = [  # where the everyday characters stand, and some very common ones
    ("cp949", 0xB0, 0xC8, "이다는을가에의한고지로사대기리시아도인스그자나해서일부정하라전원수상장보구동주비성명금국안신여제마우용화입경조은트드르니"),
    ("cp932", 0x88, 0x97, ""), ("gb18030", 0xB0, 0xD7, "的一是不了在人有我他这中大来上国个到说们为子和你地出道也时年得就那要下以生会自着去之过家学对可里后小么心多天而能好都然没日于起成事只作当想看文无开手用主行方又如前所本见经头面公同三已老从动两长知民样现分将外但身些与高意进把法此实回二理美点月明其种声全工己话儿者向情部正名定女问力机给等几很业最间新什打便位因重被走电四第门相次东政海口使教西再平真听世气信北少关并内加化由却代军产入先山五太水万市州省岛亚利尼斯名姓城金额价数量日期"),
    ("big5", 0xA4, 0xC6, "的一是不了在人有我他這中大來上國個到說們為子和你地出道也時年得就那要下以生會自著去之過家學對可里後小麼心多天而能好都然沒日於起成事只作當想看文無開手用主行方又如前所本見經頭面公同三已老從動兩長知民樣現分將外但身些與高意進把法此實回二理美點月明其種聲全工己話兒者向情部正名定女問力機給等幾很業最間新什打便位因重被走電四第門相次東政海口使教西再平真聽世氣信北少關並內加化由卻代軍產入先山五太水萬市州省島亞利尼斯姓城金額價數量期")]


def guesses(raw):
    """Readings of text that is not UTF-8, the best first: (score, encoding, text)."""
    out = []
    letters_of = lambda text: Counter("".join(set(text.replace("İ", "i").lower().split())))  # every word counts once
    for order, (enc, letters) in enumerate(OLD):
        try:
            text = raw.decode(enc)
        except UnicodeDecodeError:
            continue
        low = {c: n for c, n in letters_of(text).items() if ord(c) > 127 and c not in "\u00a0\u200e\u200f"} or {"": 1}
        good, top = (sum(w for c, w in low.items() if c in known) / sum(low.values()) for known in (letters, letters[:10]))
        latin = letters[0] < "\u0250"
        words = {w for w in re.findall(r"[^\W\d_]+", text) if not w.isascii()}
        strange = sum(bool(re.search(r"[^\x00-\x7f]{3}", w) if latin else re.search("[a-zA-Z]", w) or re.search(r"[а-яёіїєґα-ωάέήίόύώ][А-ЯЁІЇЄҐΑ-Ω]", w)) for w in words)
        shout = sum(w.isupper() and len(w) > 1 for w in words)
        out.append(((2 * good + top) / 3 - (strange + shout / 30) / (len(words) or 1) - order / 1000 - (enc in ("mac-roman", "cp850")) / 6, enc, text))
    for order, (enc, first, last, common) in enumerate(ASIA):
        try:
            text = raw.decode(enc)
        except UnicodeDecodeError:
            continue
        wide = {c: n for c, n in letters_of(text).items() if ord(c) > 127} or {"?": 1}
        usual = sum(w * (first <= c.encode(enc)[0] <= last or "\u3040" <= c <= "\u30ff" and enc == "cp932" or c in "、。，；：（）「」！？　・") for c, w in wide.items())
        top = sum(w for c, w in wide.items() if c in common or "\u3040" <= c <= "\u30ff")
        out.append(((2 * usual + top) / (3 * sum(wide.values())) - order / 1000, enc, text))
    best = {}
    for score, enc, text in sorted(out, key=lambda x: -x[0]):
        best.setdefault(enc, (score, enc, text))
    return list(best.values())


def amounts(values, mark, decimal=None, arabic=False):
    """A number for every cell, or None. (5.00) and 5.00 DR are money going out."""
    # Where nothing else in the column settles it, 54.990 means thousands (Indonesia, Vietnam, Chile), but fils in Arabic statements.
    comma, out = decimal == "," if decimal else decimal_comma([*(v for v in values if v and v.strip()), "0.5" if arabic else "900"], mark), []
    for v in (v or "" for v in values):
        try:
            n = number(v, comma)
            out.append(-abs(n) if re.search(r"\(.*\d.*\)|\d\s*(?:DR|Dr)\.?\s*$", v) else n)
        except InvalidOperation:
            out.append(None)
    return out


def fits(kind, values, mark):
    """Does the content of a column match its name? "Value date" is no amount, and "Debit/Credit" can hold words."""
    full = [v for v in values if (v or "").strip()]
    if kind == "text":
        return sum(bool(WORD.search(v)) for v in full) > len(full) / 2
    read = dates(full)[0] if kind == "date" else amounts(full, mark)
    return sum(x is not None for x in read) > len(full) / 2


def column(head, rows, mark, kind):
    plain = {h: re.sub(rf"[^\w{MARKS}]+", "_", unicodedata.normalize("NFC", h).casefold()).strip("_") for h in head if h}
    for word in (unicodedata.normalize("NFC", w).casefold() for w in NAMES[kind].split()):
        for test in (lambda p: p == word, lambda p: word in (p if len(word) > 4 or not word.isascii() else p.split("_"))):
            for h, p in plain.items():
                if test(p) and fits(kind, [r[h] for r in rows], mark):
                    return h


def table(text, given):
    """The rows, the columns and the separator, or what was missing. Lines before the header, such as the account holder, are skipped."""
    lines, head_seen, missing = text.splitlines(keepends=True), None, None
    for i, line in enumerate(lines[:60]):
        mark = max(",;\t|", key=line.count)
        if not line.count(mark):
            continue
        rows = [r for r in csv.DictReader(io.StringIO("".join(lines[i:]), newline=""), delimiter=mark, restval="") if len([v for v in r.values() if v]) > 1]
        head = [h for h in (rows[0] if rows else []) if h]
        pick = lambda k, *kinds: (given[k] if given[k] in head else None) if given[k] else next(filter(None, (column(head, rows, mark, x) for x in kinds)), None)
        col = {"date": pick("date", "date"), "text": pick("text", "text"), "amount": pick("amount", "out", "amount")}
        if all(col.values()):
            return rows, col, mark
        lost = [k for k, v in col.items() if not v]
        if head and (missing is None or len(lost) < len(missing)):
            head_seen, missing = head, lost
    return head_seen, missing


def read(path, given, encoding):
    raw = open(path, "rb").read()
    try:
        texts = [raw.decode(encoding or ("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"))]
    except (UnicodeDecodeError, LookupError):
        texts = [t for _, _, t in guesses(raw)[:4]] or [raw.decode("cp1252", errors="replace")]
    tries = [table(t, given) for t in texts]
    if found := [t for t in tries if len(t) == 3]:
        return found[0]
    head, missing = tries[0]
    if not head:
        sys.exit("error: this is not a table with a header and rows")
    sys.exit(f"error: cannot tell which column holds the {' and the '.join(missing)}; name it with {' '.join('--' + k for k in missing)}. The file has: {', '.join(head)}")


def merchant(text):
    words = [w for w in WORD.findall(re.sub(r"\S*\d\S*", " ", unicodedata.normalize("NFC", text))) or WORD.findall(text)]
    return " ".join(words[:4]).casefold()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    for k in ("date", "text", "amount"):
        p.add_argument(f"--{k}", help=f"name of the column with the {k}")
    p.add_argument("--month-first", action="store_true", default=None, help="dates are month/day/year")
    p.add_argument("--decimal", choices=[".", ","], help="the sign before the cents, when an amount was read wrong")
    p.add_argument("--encoding", help="only when letters come out wrong, such as cp1251")
    a = p.parse_args()
    data, col, mark = read(a.file, vars(a), a.encoding)
    days, unsure = dates([r[col["date"]] for r in data], a.month_first)
    items = [(d, r[col["text"]] or "", v) for d, r, v in zip(days, data, amounts([r[col["amount"]] for r in data], mark, a.decimal, bool(re.search("[\u0600-\u06ff]", " ".join(col.values())))))]
    rows = items
    side = next((c for c in data[0] if c and c != col["amount"] and len(data) > 1 and {(r[c] or "").strip().casefold() for r in data} - {""} <= OUT | IN and any((r[c] or "").strip() for r in data)), None)
    if side:  # a column that says whether money came in or went out
        items = [x for x, r in zip(items, data) if (r[side] or "").strip().casefold() in OUT]
    skipped = sum(d is None or v is None and bool((r[col["amount"]] or "").strip()) for (d, _, v), r in zip(items, data))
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
            fit = sum(lo <= g <= hi for g in gaps)
            if len(hits) >= least and lo <= median(gaps) <= hi and fit >= 0.75 * len(gaps):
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
    d, r, v = next((d, r, v) for (d, _, v), r in zip(rows, data) if d and v)
    print(f"columns {col['date']!r}, {col['text']!r}, {col['amount']!r}; for example {r[col['date']].strip()!r} was read as {d} and {r[col['amount']].strip()!r} as {v:,}")
    print(f"{len(items)} charges read, {len(found)} repeat. Still running: {sum(f[0] for f in active):,.2f} a year\n")
    print("merchant | how often | last charge | a year | times | last date | note")
    for year, name, label, last, n, day, note in found:
        print(f"{name} | {label} | {last:,.2f} | {year:,.2f} | {n} | {day} | {note}")
    if unsure:
        print("\nnote: the dates could be day/month or month/day; read as day/month. Check one with the user, and use --month-first if needed.")
    if skipped:
        print(f"\nnote: {skipped} rows had no readable date or amount and were left out")


if __name__ == "__main__":
    try:
        main()
    except (UnicodeDecodeError, csv.Error):
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
