"""Check the general skills with the ways of writing of the whole world, on many random cases. Not needed for normal use.

  pip install babel phonenumbers python-stdnum jdatetime
  python tests/check_countries.py
"""
import random
import re
import subprocess
import sys
import tempfile
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from conftest import SKILLS, load as shared  # noqa: E402
from test_everyday import load  # noqa: E402

R = random.Random(2026)
# locale | date | text | amount or money out | money in | old encoding | 0: no cents, 1: cents, 3: three decimals
STATEMENTS = """\
en_US|Transaction Date|Description|Amount||cp1252|1
en_GB|Date|Description|Money Out|Money In|cp1252|1
en_IN|Date|Narration|Withdrawal Amt.|Deposit Amt.|cp1252|1
en_AU|Date|Transaction Details|Debit|Credit|cp1252|1
en_CA|Date|Description|Withdrawals|Deposits|cp1252|1
en_ZA|Date|Description|Amount||cp1252|1
en_NG|Trans Date|Narration|Debit|Credit|cp1252|1
es_ES|Fecha|Concepto|Importe||cp1252|1
es_MX|Fecha|Descripción|Cargo|Abono|cp1252|1
es_CO|Fecha|Descripción|Valor||cp1252|0
es_CL|Fecha|Descripción|Cargos|Abonos|cp1252|0
es_AR|Fecha|Descripción|Débito|Crédito|cp1252|1
pt_BR|Data|Histórico|Valor||cp1252|1
pt_PT|Data|Descrição|Montante||cp1252|1
fr_FR|Date opération|Libellé|Débit|Crédit|cp1252|1
fr_CA|Date|Description|Retraits|Dépôts|cp1252|1
de_DE|Buchungstag|Verwendungszweck|Betrag||cp1252|1
de_CH|Datum|Beschreibung|Belastung|Gutschrift|cp1252|1
de_AT|Buchungsdatum|Verwendungszweck|Betrag||cp1252|1
it_IT|Data|Descrizione|Uscite|Entrate|cp1252|1
nl_NL|Datum|Omschrijving|Bedrag||cp1252|1
pl_PL|Data operacji|Opis operacji|Kwota||cp1250|1
cs_CZ|Datum|Popis|Částka||cp1250|1
hu_HU|Dátum|Közlemény|Összeg||cp1250|0
ro_RO|Data|Descriere|Debit|Credit|cp1250|1
tr_TR|Tarih|Açıklama|Tutar||cp1254|1
ru_RU|Дата операции|Описание|Сумма||cp1251|1
uk_UA|Дата|Призначення платежу|Сума||cp1251|1
bg_BG|Дата|Описание|Сума||cp1251|1
el_GR|Ημερομηνία|Περιγραφή|Ποσό||cp1253|1
sv_SE|Datum|Beskrivning|Belopp||cp1252|1
da_DK|Dato|Tekst|Beløb||cp1252|1
nb_NO|Dato|Beskrivelse|Beløp||cp1252|1
fi_FI|Päivämäärä|Selite|Määrä||cp1252|1
id_ID|Tanggal|Keterangan|Debet|Kredit|cp1252|0
vi_VN|Ngày giao dịch|Nội dung|Số tiền|||0
th_TH|วันที่|รายการ|ถอนเงิน|ฝากเงิน|cp874|1
ja_JP|日付|お取引内容|お支払金額|お預り金額|cp932|0
zh_CN|交易日期|交易说明|支出金额|收入金额|gb18030|1
zh_TW|交易日期|摘要|支出|存入|big5|0
ko_KR|거래일자|적요|출금액|입금액|cp949|0
hi_IN|दिनांक|विवरण|राशि|||1
bn_BD|তারিখ|বিবরণ|পরিমাণ|||1
ar_IQ|التاريخ|البيان|مدين|دائن|cp1256|0
ar_EG|التاريخ|الوصف|المبلغ||cp1256|1
ar_KW|التاريخ|البيان|مدين|دائن|cp1256|3
fa_IR|تاریخ|شرح|برداشت|واریز|cp1256|0
he_IL|תאריך|תיאור|חובה|זכות|cp1255|1
sw_KE|Tarehe|Maelezo|Kiasi||cp1252|1"""
ENCODINGS = {"cp1250": "pl cs sk hu ro sl hr", "cp1251": "ru uk bg sr mk be", "cp1252": "de fr es it pt nl sv da nb fi is ca", "cp1253": "el", "cp1254": "tr az", "cp1255": "he", "cp1256": "ar fa ur", "cp1257": "lt lv et",
             "cp874": "th", "cp932": "ja", "gb18030": "zh", "big5": "zh_Hant", "cp949": "ko", "koi8-r": "ru", "cp866": "ru"}


def amounts():
    """Prices as every locale of the Unicode project writes them."""
    from babel import Locale, localedata
    from babel.numbers import format_currency, get_territory_currencies
    m, n, wrong, refused, places = load("shared-expenses-settler/scripts/settle.py"), 0, 0, 0, localedata.locale_identifiers()
    for name in places:
        at = Locale.parse(name)
        for currency in ["USD", "EUR"] + list(get_territory_currencies(at.territory) if at.territory else [])[:2]:
            for size in (99, 5000, 400000, 30000000):
                values = [Decimal(R.randrange(100, size * 100)) / 100 for _ in range(6)]
                cells = [format_currency(v, currency, locale=at) for v in values]
                for mark in ",;":
                    comma = m.decimal_comma(cells, mark)
                    for v, cell in zip(values, cells):
                        n += 1
                        try:
                            wrong += abs(m.number(cell, comma) - v) > Decimal("0.5")  # currencies without cents are printed rounded
                        except InvalidOperation:
                            refused += 1
    return f"{n:,} prices written by the rules of {len(places):,} locales: {wrong} read wrongly, {refused} refused with a message"


def statements():
    """Bank statements with the columns, dates, numbers and old encodings of each country, with and without lines before the header."""
    import jdatetime
    from babel.dates import format_date
    from babel.numbers import format_decimal
    script, n, bad, skipped = SKILLS["recurring-charges-finder"] / "scripts" / "recurring.py", 0, 0, 0
    rows = [line.split("|") for line in STATEMENTS.splitlines()]
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / "statement.csv"
        for at, *names, code, cents in rows:
            heads = [x for x in names if x]
            pattern = {"0": "#,##0", "1": "#,##,##0.00" if at in ("en_IN", "hi_IN", "bn_BD") else "#,##0.00", "3": "#,##0.000"}[cents]
            money = lambda v: format_decimal(v, format=pattern, locale=at)
            mark = ";" if format_decimal(1.5, locale=at)[1] == "," else ","
            for style in ("short", "medium"):
                for encoding in filter(None, ("utf-8", code)):
                    for before in ([], ["Account holder: X Y", "Period 2026", ""]):
                        price = Decimal(R.choice(["9900", "54990", "149000"] if cents == "0" else ["3.500"] if cents == "3" else ["9.99", "12.99", "17.99"]))
                        items = [(date(2026, m, 17), f"STREAMBOX {R.randint(1000, 9999)}", -price) for m in range(1, 12)]
                        items += [(date(2026, R.randint(1, 11), R.randint(1, 28)), "SHOP" + R.choice("ABCDEFGH") * 3 + f" {R.randint(10, 99)}", -Decimal(R.randint(3, 900)) * (1000 if cents == "0" else 1)) for _ in range(33)]
                        items.append((date(2026, 6, 30), "SALARY", Decimal(2500) * (1000 if cents == "0" else 1)))
                        lines = before + [mark.join(heads)]
                        for day, text, v in sorted(items):
                            shown = jdatetime.date.fromgregorian(date=day).strftime("%Y/%m/%d") if at == "fa_IR" else format_date(day, style, locale=at)
                            cells = [shown, text] + ([money(-v) if v < 0 else "", money(v) if v > 0 else ""] if len(heads) == 4 else [money(v)])
                            lines.append(mark.join(f'"{c}"' for c in cells))
                        try:
                            file.write_bytes("\r\n".join(lines).encode(encoding))
                        except UnicodeEncodeError:
                            skipped += 1
                            continue
                        out = subprocess.run([sys.executable, str(script), str(file)], capture_output=True, text=True, encoding="utf-8").stdout
                        n += 1
                        bad += not re.search(rf"streambox \| monthly \| {re.escape(f'{price:,.2f}')} \|.*\| 11 \| 2026-11-17", out, re.I)
    return f"{n} statements in the formats of {len(rows)} countries: {bad} read wrongly ({skipped} more cannot be written in the old encoding)"


def phones():
    """Example numbers of every region, in three ways of writing, inside three languages."""
    import phonenumbers as p
    redact, n, left = load("private-data-redactor/scripts/redact.py").redact, 0, 0
    for region in sorted(p.SUPPORTED_REGIONS):
        for kind in (p.PhoneNumberType.FIXED_LINE, p.PhoneNumberType.MOBILE):
            number = p.example_number_for_type(region, kind)
            for form in (p.PhoneNumberFormat.NATIONAL, p.PhoneNumberFormat.INTERNATIONAL, p.PhoneNumberFormat.E164) if number else ():
                for text in ("Contact: {} (home)", "请联系{}谢谢", "اتصل {} غدا"):
                    n += 1
                    left += bool(re.search(r"\d{3}", redact(text.format(p.format_number(number, form)), [])[0]))
    return f"{n:,} sentences with phone numbers of {len(p.SUPPORTED_REGIONS)} regions: {left} not hidden (4 to 8 digits that could be an amount; the program lists those with six or more)"


def encodings():
    """Names of countries and languages in old encodings: is the first reading the right one?"""
    from babel import Locale
    guesses, share, pairs = shared("shared/files.py").guesses, {}, 0
    for code, languages in ENCODINGS.items():
        for language in languages.split():
            pairs += 1
            at, words = Locale.parse(language), []
            for w in [*map(str, at.territories.values()), *map(str, at.languages.values())]:
                w = w.translate(str.maketrans("șțȘȚ", "şţŞŢ")) if language == "ro" else w
                try:
                    w.encode(code)
                    words.append(w)
                except UnicodeEncodeError:
                    pass
            for size in (4, 12, 60):
                for _ in range(60):
                    text = "id;name\n" + "\n".join(f"{i};{w}" for i, w in enumerate(R.sample(words, min(size, len(words)))))
                    raw = text.encode(code)
                    try:
                        raw.decode("utf-8")
                    except UnicodeDecodeError:
                        found = guesses(raw)
                        share.setdefault(size, []).append(bool(found) and found[0][2] == text)
    return f"{pairs} pairs of language and old encoding: " + ", ".join(f"{sum(v) / len(v):.1%} right with {k} names in the file" for k, v in share.items())


def bank_numbers():
    from stdnum.ar import cbu
    from stdnum.us import rtn
    m, bad, n = load("iban-check/scripts/iban.py"), 0, 0
    for _ in range(100000):
        x = "".join(R.choice("0123456789") for _ in range(9))
        if m.check(x)[1] == "":  # the library also accepts beginnings that no bank uses
            bad += not rtn.is_valid(x)
        a = "".join(R.choice("0123456789") for _ in range(20))
        first = a[:7] + str(-m.weigh(a[:7], (7, 1, 3, 9, 7, 1, 3)) % 10)
        x = first + a[7:] + str(-m.weigh(a[7:], (3, 9, 7, 1) * 3 + (3,)) % 10)
        if R.random() < 0.5:
            i = R.randrange(22)
            x = x[:i] + R.choice("0123456789") + x[i + 1:]
        bad += (m.check(x)[1] == "") != cbu.is_valid(x)
        n += 2
    return f"{n:,} bank numbers of the USA and Argentina, compared with python-stdnum: {bad} different"


if __name__ == "__main__":
    for job in (amounts, statements, phones, encodings, bank_numbers):
        print(job(), flush=True)
