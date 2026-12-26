"""Reads a bank or card statement of any country. Used by the program beside it.

  s = Statement("statement.xlsx")            or statements(["january.csv", "february.csv"]) for several files as one
  s.items       [(date, text, amount)], what went out as a positive amount
  s.income      the same for what came in, when the file shows it
  s.how         one line that says which columns were taken and how a date and an amount were read
"""
import re
import sys
import unicodedata
from collections import Counter
from decimal import InvalidOperation

from figures import MARKS, WORD, dates, decimal_comma, number
from files import guesses, is_utf8, load, rows

NAMES = {  # column names in many languages; the first one that fits wins
    "date": "date datum buchungstag buchung valuta fecha data дата tarih tanggal päivä pvm dato dátum dată ημερομηνία ngày วันที่ วันเดือนปี दिनांक तारीख तिथि তারিখ تاريخ تاریخ תאריך 日付 日期 交易日 取引日 利用日 날짜 거래일 이용일 일자 tarehe petsa",
    "text": "merchant payee beneficiary empfänger begünstigter beguenstigter verwendungszweck zweck narration particulars description descripción descripcion concepto libellé libelle descrizione causale descrição descricao histórico historico "
            "omschrijving beschreibung opis описание назначение опис призначення açıklama aciklama keterangan uraian beskrivning beskrivelse selite saaja popis leírás közlemény descriere περιγραφή αιτιολογία nội_dung mô_tả diễn_giải "
            "说明 說明 摘要 描述 商户 商戶 内容 利用店名 적요 가맹점 내용 รายละเอียด รายการ विवरण বিবরণ البيان بيان الوصف التفاصيل شرح توضیحات תיאור פרטים maelezo details memo text buchungstext tekst name naam",
    "out": "debit withdrawal paid_out money_out outflow debits lastschrift belastung ausgang soll debet retrait débit cargo cargos débito saída saida retiro uscite addebito расход списание витрата çıkış borç uttag utgift výdaj terhelés 支出 出金 お支払 支払 출금 지출 ถอน หัก नामे निकासी উত্তোলন مدين سحب برداشت בחובה חובה",
    "amount": "amount betrag umsatz importe monto montant importo valor montante bedrag kwota сумма сума tutar jumlah nominal belopp beløb beløp määrä summa částka castka összeg suma ποσό số_tiền 金额 金額 금액 จำนวนเงิน राशि পরিমাণ المبلغ مبلغ القيمة סכום kiasi halaga amt value",
    "in": "credit deposit paid_in money_in inflow credits gutschrift eingang haben crédit credito crédito abono abonos ingreso ingresos entrada entradas entrate accredito avere bijschrijving приход зачисление надходження kredit wpływy uznania příjem "
          "bevétel jóváírás încasare πίστωση alacak giriş yatan insättning innskudd indbetaling pano setoran masuk pemasukan ghi_có có 收入 存入 入金 お預り金額 お預かり金額 입금 맡기신금액 입금액 เงินเข้า ฝาก เครดิต जमा জমা دائن الدائن إيداع بستانکار واریز זכות",
}
OUT = set("debit debits dr d s soll af out débit débito debe cargo расход списание дебет 支出 出金 출금 지출 مدين חובה ut withdrawal".split())
IN = set("credit credits cr c h haben bij in crédit crédito haber abono приход зачисление кредит 收入 入金 입금 수입 دائن זכות deposit".split())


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
    full = [v for v in values if v.strip()]
    if kind == "text":
        return sum(bool(WORD.search(v)) for v in full) > len(full) / 2
    read = dates(full)[0] if kind == "date" else amounts(full, mark)
    return sum(x is not None for x in read) > len(full) / 2


def column(head, data, mark, kind):
    plain = {h: re.sub(rf"[^\w{MARKS}]+", "_", unicodedata.normalize("NFC", h).casefold()).strip("_") for h in head if h}
    for word in (unicodedata.normalize("NFC", w).casefold() for w in NAMES[kind].split()):
        for test in (lambda p: p == word, lambda p: word in (p if len(word) > 4 or not word.isascii() else p.split("_"))):
            for h, p in plain.items():
                if test(p) and fits(kind, [r[h] for r in data], mark):
                    return h


def find(lines, given):
    """(rows, columns), or (header, what is missing). Lines before the header, such as the account holder, are skipped."""
    head_seen, missing = None, None
    for i, (_, head) in enumerate(lines[:60]):
        head = [h.strip() for h in head]
        data = [dict(zip(head, [*cells, *[""] * len(head)])) for _, cells in lines[i + 1:] if sum(bool(c.strip()) for c in cells) > 1]
        if sum(map(bool, head)) < 2 or not data:
            continue
        pick = lambda k, *kinds: (given[k] if given[k] in head else None) if given.get(k) else next(filter(None, (column(head, data, lines.mark, x) for x in kinds)), None)
        col = {"date": pick("date", "date"), "text": pick("text", "text"), "amount": pick("amount", "out", "amount")}
        if all(col.values()):
            return data, col
        lost = [k for k, v in col.items() if not v]
        if missing is None or len(lost) < len(missing):
            head_seen, missing = [h for h in head if h], lost
    return head_seen, missing


class Statement:
    def __init__(self, path, given=None, encoding=None, month_first=None, decimal=None):
        kind, raw, _ = load(path)
        tries = [encoding] if encoding or kind != "text" or is_utf8(raw) else [e for _, e, _ in guesses(raw)[:4]] or [None]
        for i, enc in enumerate(tries):  # the right reading of an old file is the one whose column names make sense
            lines = rows(path, enc)
            data, col = find(lines, given or {})
            if isinstance(col, dict):
                break
            first = first if i else (data, col)
        else:
            head, missing = first
            if not head:
                sys.exit("error: this is not a table with a header and rows")
            sys.exit(f"error: cannot tell which column holds the {' and the '.join(missing)}; name it with {' '.join('--' + k for k in missing)}. The file has: {', '.join(head)}")
        cell = lambda r, k: (r.get(col[k]) or "").strip()
        arabic = bool(re.search("[\u0600-\u06ff]", " ".join(col.values())))
        days, self.unsure = dates([r[col["date"]] for r in data], month_first)
        values = amounts([r[col["amount"]] for r in data], lines.mark, decimal, arabic)
        side = next((c for c in data[0] if c and c != col["amount"] and len(data) > 1 and {(r[c] or "").strip().casefold() for r in data} - {""} <= OUT | IN and any((r[c] or "").strip() for r in data)), None)
        out = [not side or cell({col["date"]: r[side]}, "date").casefold() in OUT for r in data]  # a column that says whether money came in or went out
        self.items = [(d, cell(r, "text"), v) for d, v, r, o in zip(days, values, data, out) if d and v and o]
        self.income = [(d, cell(r, "text"), v) for d, v, r, o in zip(days, values, data, out) if d and v and not o]
        self.skipped = sum(d is None or v is None and bool(cell(r, "amount")) for d, v, r in zip(days, values, data))
        if any(v < 0 for _, _, v in self.items):
            self.items, self.income = [(d, t, -v) for d, t, v in self.items if v < 0], self.income + [x for x in self.items if x[2] > 0]
        extra = column([h for h in data[0] if h and h not in col.values()], data, lines.mark, "in")
        if not self.income and not side and extra:
            self.income = [(d, cell(r, "text"), abs(v)) for d, r, v in zip(days, data, amounts([r[extra] for r in data], lines.mark, decimal, arabic)) if d and v]
        d, r, v = next(((d, r, v) for d, r, v in zip(days, data, values) if d and v), (None, data[0], None))
        self.how = f"columns {col['date']!r}, {col['text']!r}, {col['amount']!r}; for example {cell(r, 'date')!r} was read as {d} and {cell(r, 'amount')!r} as {v or 0:,}"


def statements(paths, *how):
    """Several files as one, such as twelve months. A line that stands in two files, because they overlap, counts once."""
    read = [Statement(p, *how) for p in paths]
    whole = read[0]
    if len(read) > 1:
        whole.how = "\n".join(f"{p}: {s.how}" for p, s in zip(paths, read))
        whole.unsure, whole.skipped = any(s.unsure for s in read), sum(s.skipped for s in read)
        for part in ("items", "income"):
            most = Counter()
            for s in read:
                most |= Counter(getattr(s, part))
            setattr(whole, part, list(most.elements()))
    return whole
