#!/usr/bin/env python3
"""Make an invoice, quote or receipt as a page to print or save as PDF, with exact totals, in 35 languages.

  python make_invoice.py items.csv --seller me.txt --buyer "Acme GmbH; Ring 7; 10115 Berlin" --number 2027-001 --date 2027-01-05 --due 14 --tax 19 --currency EUR --lang de -o invoice.html
  python make_invoice.py month.xlsx --seller me.txt --date 2027-01-31 --currency INR --tax 9+9 --tax-name CGST+SGST -o all.html     many invoices, from the columns number and buyer

Columns of the Excel, OpenDocument or CSV file: description, qty, unit_price, and optionally unit, discount (5.00 or 10%), tax (rate of the line, or 9+9), number, buyer, due
Texts such as --seller are a file, or lines with ; between them.
"""
import argparse
import base64
import html
import os
import re
import sys
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from figures import decimal_comma, number
from files import fields, read

KEYS = "invoice quote receipt number date due from to description qty price discount tax amount subtotal total paid open payment notes".split()
WORDS = {k: dict(zip(KEYS, v.split("|"))) for k, v in (line.split(": ", 1) for line in """
en: Invoice|Quote|Receipt|No.|Date|Due date|From|Bill to|Description|Qty|Unit price|Discount|Tax|Amount|Subtotal|Total|Paid|Amount due|Payment|Notes
ar: فاتورة|عرض سعر|إيصال|رقم|التاريخ|تاريخ الاستحقاق|من|إلى|الوصف|الكمية|سعر الوحدة|الخصم|الضريبة|المبلغ|المجموع الفرعي|الإجمالي|المدفوع|المبلغ المستحق|الدفع|ملاحظات
bn: চালান|দরপত্র|রসিদ|নং|তারিখ|পরিশোধের শেষ তারিখ|বিক্রেতা|ক্রেতা|বিবরণ|পরিমাণ|একক মূল্য|ছাড়|ভ্যাট|টাকা|উপমোট|মোট|পরিশোধিত|বাকি|পরিশোধ|মন্তব্য
cs: Faktura|Cenová nabídka|Stvrzenka|Č.|Datum|Splatnost|Dodavatel|Odběratel|Popis|Množství|Cena za jednotku|Sleva|DPH|Částka|Mezisoučet|Celkem|Zaplaceno|K úhradě|Platba|Poznámky
da: Faktura|Tilbud|Kvittering|Nr.|Dato|Forfaldsdato|Fra|Til|Beskrivelse|Antal|Stykpris|Rabat|Moms|Beløb|Subtotal|I alt|Betalt|At betale|Betaling|Bemærkninger
de: Rechnung|Angebot|Quittung|Nr.|Datum|Fällig am|Von|An|Beschreibung|Menge|Einzelpreis|Rabatt|MwSt.|Betrag|Zwischensumme|Gesamtbetrag|Bezahlt|Zu zahlen|Zahlung|Hinweise
el: Τιμολόγιο|Προσφορά|Απόδειξη|Αρ.|Ημερομηνία|Λήξη πληρωμής|Από|Προς|Περιγραφή|Ποσότητα|Τιμή μονάδας|Έκπτωση|ΦΠΑ|Ποσό|Υποσύνολο|Σύνολο|Πληρωμένο|Πληρωτέο ποσό|Πληρωμή|Σημειώσεις
es: Factura|Presupuesto|Recibo|N.º|Fecha|Vencimiento|De|Para|Descripción|Cant.|Precio unitario|Descuento|IVA|Importe|Subtotal|Total|Pagado|Importe pendiente|Pago|Notas
fa: فاکتور|پیش‌فاکتور|رسید|شماره|تاریخ|سررسید|فروشنده|خریدار|شرح|تعداد|قیمت واحد|تخفیف|مالیات|مبلغ|جمع جزء|جمع کل|پرداخت‌شده|مبلغ قابل پرداخت|پرداخت|توضیحات
fi: Lasku|Tarjous|Kuitti|Nro|Päiväys|Eräpäivä|Myyjä|Ostaja|Kuvaus|Määrä|Yksikköhinta|Alennus|ALV|Summa|Välisumma|Yhteensä|Maksettu|Maksettavaa|Maksutiedot|Lisätiedot
fil: Invoice|Quotation|Resibo|Blg.|Petsa|Takdang petsa|Mula kay|Para kay|Paglalarawan|Dami|Presyo bawat isa|Diskuwento|VAT|Halaga|Subtotal|Kabuuan|Nabayaran|Babayaran|Paraan ng pagbabayad|Mga tala
fr: Facture|Devis|Reçu|N°|Date|Échéance|De|À|Description|Qté|Prix unitaire|Remise|TVA|Montant|Sous-total|Total|Payé|Reste à payer|Paiement|Remarques
he: חשבונית|הצעת מחיר|קבלה|מס׳|תאריך|לתשלום עד|מאת|לכבוד|תיאור|כמות|מחיר ליחידה|הנחה|מע״מ|סכום|סכום ביניים|סה״כ|שולם|יתרה לתשלום|תשלום|הערות
hi: चालान|कोटेशन|रसीद|संख्या|दिनांक|देय तिथि|विक्रेता|खरीदार|विवरण|मात्रा|इकाई मूल्य|छूट|GST|राशि|उप-योग|कुल|भुगतान किया गया|देय राशि|भुगतान|टिप्पणियाँ
hu: Számla|Árajánlat|Nyugta|Szám|Dátum|Fizetési határidő|Eladó|Vevő|Megnevezés|Mennyiség|Egységár|Kedvezmény|ÁFA|Összeg|Részösszeg|Végösszeg|Kifizetve|Fizetendő|Fizetés|Megjegyzés
id: Faktur|Penawaran|Kwitansi|No.|Tanggal|Jatuh tempo|Dari|Kepada|Deskripsi|Qty|Harga satuan|Diskon|PPN|Jumlah|Subtotal|Total|Dibayar|Sisa tagihan|Pembayaran|Catatan
it: Fattura|Preventivo|Ricevuta|N.|Data|Scadenza|Da|A|Descrizione|Q.tà|Prezzo unitario|Sconto|IVA|Importo|Subtotale|Totale|Pagato|Da pagare|Pagamento|Note
ja: 請求書|見積書|領収書|番号|日付|支払期限|請求元|請求先|内容|数量|単価|値引き|消費税|金額|小計|合計|入金済み|お支払い金額|お支払い方法|備考
ko: 청구서|견적서|영수증|번호|날짜|지급 기한|공급자|공급받는 자|내역|수량|단가|할인|부가세|금액|소계|합계|납부액|청구 잔액|결제 방법|비고
ms: Invois|Sebut harga|Resit|No.|Tarikh|Tarikh akhir bayaran|Daripada|Kepada|Keterangan|Kuantiti|Harga seunit|Diskaun|Cukai|Amaun|Subjumlah|Jumlah|Dibayar|Amaun perlu dibayar|Bayaran|Nota
nl: Factuur|Offerte|Kwitantie|Nr.|Datum|Vervaldatum|Van|Aan|Omschrijving|Aantal|Stukprijs|Korting|Btw|Bedrag|Subtotaal|Totaal|Betaald|Te betalen|Betaling|Opmerkingen
no: Faktura|Tilbud|Kvittering|Nr.|Dato|Forfallsdato|Fra|Til|Beskrivelse|Antall|Enhetspris|Rabatt|MVA|Beløp|Delsum|Totalt|Betalt|Å betale|Betaling|Merknader
pl: Faktura|Oferta|Pokwitowanie|Nr|Data|Termin płatności|Sprzedawca|Nabywca|Opis|Ilość|Cena jedn.|Rabat|VAT|Kwota|Suma częściowa|Razem|Zapłacono|Do zapłaty|Płatność|Uwagi
pt: Fatura|Orçamento|Recibo|N.º|Data|Vencimento|De|Para|Descrição|Qtd.|Preço unitário|Desconto|IVA|Valor|Subtotal|Total|Pago|Valor a pagar|Pagamento|Observações
ro: Factură|Ofertă|Chitanță|Nr.|Data|Scadența|Furnizor|Client|Descriere|Cant.|Preț unitar|Reducere|TVA|Valoare|Subtotal|Total|Achitat|De plată|Plată|Observații
ru: Счёт|Коммерческое предложение|Квитанция|№|Дата|Оплатить до|От|Кому|Описание|Кол-во|Цена|Скидка|НДС|Сумма|Подытог|Итого|Оплачено|К оплате|Оплата|Примечания
sv: Faktura|Offert|Kvitto|Nr|Datum|Förfallodatum|Från|Till|Beskrivning|Antal|À-pris|Rabatt|Moms|Belopp|Delsumma|Totalt|Betalt|Att betala|Betalning|Övrigt
sw: Ankara|Makadirio ya bei|Risiti|Na.|Tarehe|Mwisho wa malipo|Kutoka kwa|Kwa|Maelezo|Idadi|Bei kwa kimoja|Punguzo|VAT|Kiasi|Jumla ndogo|Jumla|Kimelipwa|Kinachodaiwa|Malipo|Maelezo ya ziada
th: ใบแจ้งหนี้|ใบเสนอราคา|ใบเสร็จรับเงิน|เลขที่|วันที่|ครบกำหนด|ผู้ขาย|ลูกค้า|รายการ|จำนวน|ราคาต่อหน่วย|ส่วนลด|ภาษีมูลค่าเพิ่ม|จำนวนเงิน|ยอดรวมย่อย|ยอดรวมทั้งสิ้น|ชำระแล้ว|ยอดที่ต้องชำระ|การชำระเงิน|หมายเหตุ
tr: Fatura|Teklif|Makbuz|No|Tarih|Son ödeme tarihi|Satıcı|Alıcı|Açıklama|Miktar|Birim fiyat|İndirim|KDV|Tutar|Ara toplam|Toplam|Ödenen|Ödenecek tutar|Ödeme|Notlar
uk: Рахунок|Комерційна пропозиція|Квитанція|№|Дата|Сплатити до|Від|Кому|Опис|К-сть|Ціна|Знижка|ПДВ|Сума|Проміжний підсумок|Разом|Сплачено|До сплати|Оплата|Примітки
ur: انوائس|کوٹیشن|رسید|نمبر|تاریخ|آخری تاریخ|منجانب|بنام|تفصیل|تعداد|فی یونٹ قیمت|رعایت|ٹیکس|رقم|ذیلی کل|کل رقم|ادا شدہ|واجب الادا رقم|ادائیگی|نوٹس
vi: Hóa đơn|Báo giá|Biên nhận|Số|Ngày|Hạn thanh toán|Bên bán|Bên mua|Mô tả|SL|Đơn giá|Giảm giá|Thuế GTGT|Thành tiền|Cộng|Tổng cộng|Đã thanh toán|Còn phải trả|Thanh toán|Ghi chú
zh: 账单|报价单|收据|编号|日期|付款截止日|卖方|买方|说明|数量|单价|折扣|税额|金额|小计|合计|已付|应付金额|付款方式|备注
zh-Hant: 請款單|報價單|收據|編號|日期|付款期限|賣方|買方|說明|數量|單價|折扣|稅額|金額|小計|總計|已付|應付金額|付款方式|備註
""".strip().splitlines())}
RTL = {"ar", "he", "fa", "ur", "ps", "sd", "ug", "yi", "ckb", "dv"}
THIN, HARD = "\u202f", "\u00a0"
# (sign before the cents, sign between thousands); everything else is written like 1,234.50
SIGNS = {**dict.fromkeys("de es it pt nl da id tr vi el ro hr sl sr mk sq is ca az fo gl kl".split(), (",", ".")), **dict.fromkeys("ru uk pl cs sk sv no nb nn fi hu bg be kk ky et lv lt hy ka uz tg".split(), (",", HARD)), "fr": (",", THIN),
         "de-CH": (".", "’"), "de-LI": (".", "’"), "it-CH": (".", "’"), "rm": (".", "’"), "pt-PT": (",", HARD), "en-ZA": (",", HARD), "fr-CA": (",", HARD), "ar-MA": (",", "."), "ar-DZ": (",", "."), "ar-TN": (",", "."),
         **dict.fromkeys((f"es-{c}" for c in "MX US PR GT HN NI SV PA DO PE".split()), (".", ","))}
WHOLE = set("JPY KRW VND CLP ISK HUF IDR PYG UGX RWF XAF XOF XPF KMF DJF GNF BIF VUV IQD IRR COP LBP LAK MMK MGA TZS UZS SYP YER".split())  # written without cents
MILS = set("BHD JOD KWD LYD OMR TND".split())
PAGE = """<!DOCTYPE html>
<html lang="@LANG@" dir="@DIR@">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@TITLE@</title>
<style>
@page{size:@PAPER@;margin:16mm}
*{box-sizing:border-box}
body{margin:0;background:#fff;color:#1c2430;font:10.5pt/1.5 system-ui,"Segoe UI",Tahoma,Arial,sans-serif}
article{max-width:178mm;margin:0 auto;padding:12mm 0}
article+article{break-before:page}
header{display:flex;justify-content:space-between;align-items:flex-start;gap:8mm;margin-bottom:9mm}
h1{margin:0;font-size:24pt;line-height:1.15;color:@COLOR@}
header img{max-height:22mm;max-width:60mm}
dl{display:grid;grid-template-columns:auto auto;gap:.5mm 5mm;margin:2mm 0 0}dt{color:#5b6675}dd{margin:0;font-weight:600}
.who{display:flex;gap:10mm;margin-bottom:9mm}.who>div{flex:1}
h2{margin:0 0 1mm;font-size:9pt;font-weight:600;color:#5b6675}
.who p,.end p{margin:0}.who p:first-of-type{font-weight:600}
table{width:100%;border-collapse:collapse}
thead{display:table-header-group}tr{break-inside:avoid}
th{font-size:9pt;color:#5b6675;text-align:start;border-bottom:1.5pt solid @COLOR@;padding:1.5mm 2mm}
td{padding:2mm;border-bottom:.5pt solid #d5dae1;vertical-align:top;overflow-wrap:anywhere}
.n{text-align:end;white-space:nowrap;font-variant-numeric:tabular-nums}
.sum{width:auto;min-width:78mm;margin:4mm 0 9mm auto;break-inside:avoid}[dir=rtl] .sum{margin:4mm auto 9mm 0}
.sum td{border:0;padding:1mm 2mm}.sum .big td{font-size:13pt;font-weight:700;border-top:1.5pt solid @COLOR@;padding-top:2mm}
.end{display:flex;gap:10mm;break-inside:avoid}.end>div{flex:1}
@media print{article{padding:0;max-width:none}}
@media(max-width:700px){article{padding:6mm 4mm}.who,.end,header{flex-wrap:wrap;gap:5mm}.who>div,.end>div{flex-basis:100%}td,th{padding:1.5mm 1mm}}
</style>
</head>
<body>
@BODY@
</body>
</html>
"""


def money(v, places, signs, indian=False):
    """1234567.5 as 1.234.567,50 or 12,34,567.50."""
    whole, _, rest = f"{abs(v):.{places}f}".partition(".")
    head, tail = (whole[:-3], whole[-3:]) if indian else ("", "")
    whole = (re.sub(r"(?<=\d)(?=(\d\d)+$)", signs[1], head) + signs[1] + tail if head else whole) if indian else re.sub(r"(?<=\d)(?=(\d{3})+$)", signs[1], whole)
    return ("-" if v < 0 else "") + whole + (signs[0] + rest if rest else "")


def text(given):
    """The lines of an address or a note: from a file, or separated by ;"""
    if not given:
        return []
    whole = read(given) if os.path.isfile(given) else given.replace(";", "\n")
    return [x.strip() for x in whole.splitlines() if x.strip()]


def rates(given):
    """The rates in "19" or "9+9"."""
    return tuple(number(x.replace("%", "")) for x in re.split(r"\+", given) if x.strip())


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("items")
    p.add_argument("-o", "--out", default="invoice.html")
    p.add_argument("--kind", choices=["invoice", "quote", "receipt"], default="invoice")
    p.add_argument("--title", help="another word at the top, such as 'Tax invoice'")
    p.add_argument("--seller", help="name, address and tax number of the seller")
    p.add_argument("--buyer", help="name and address of the buyer")
    p.add_argument("--payment", help="how to pay, such as the bank details")
    p.add_argument("--notes", help="other texts, such as why there is no tax")
    p.add_argument("--number")
    p.add_argument("--date", default=str(date.today()))
    p.add_argument("--due", help="a date, or a number of days")
    p.add_argument("--tax", type=rates, default=(), help="rate in percent for lines without their own; 9+9 for two taxes")
    p.add_argument("--tax-name", help="what the tax is called, such as GST or CGST+SGST")
    p.add_argument("--tax-included", action="store_true", help="the prices already contain the tax")
    p.add_argument("--discount", help="on the whole invoice: 50 or 5%%")
    p.add_argument("--paid", type=number, default=Decimal(0))
    p.add_argument("--currency", required=True, help="three letters, such as EUR")
    p.add_argument("--decimals", type=int, help="digits after the decimal sign; the default follows the currency")
    p.add_argument("--lang", default="en", help="language of the words: " + ", ".join(WORDS) + "; with a country, such as es-MX, for its way of writing numbers")
    p.add_argument("--words", help="for any other language: the 20 English words of this script, translated and joined with |")
    p.add_argument("--columns", help='other column names in the file, such as "qty=Menge, unit_price=Einzelpreis"')
    p.add_argument("--logo", help="a picture (PNG, JPEG or SVG)")
    p.add_argument("--color", default="#1f4e79")
    p.add_argument("--paper", choices=["A4", "Letter"], default="A4")
    a = p.parse_args()
    lang = a.lang.replace("_", "-")
    base = "zh-Hant" if re.match("zh-(Hant|TW|HK|MO)", lang) else lang.split("-")[0]
    base = {"nb": "no", "nn": "no", "tl": "fil"}.get(base, base)
    words = dict(zip(KEYS, (w.strip() for w in a.words.split("|")))) if a.words else WORDS.get(base)
    if not words or len(words) != len(KEYS) or not all(words.values()):
        sys.exit(f"error: this language needs --words with {len(KEYS)} texts joined by |: " + "|".join(WORDS["en"].values()))
    currency, signs = a.currency.upper(), SIGNS.get(lang) or SIGNS.get(lang.split("-")[0]) or (".", ",")
    if not re.fullmatch("[A-Z]{3}", currency) or not re.fullmatch(r"#[0-9a-fA-F]{6}", a.color):
        sys.exit("error: write the currency like EUR and the color like #1f4e79")
    places = a.decimals if a.decimals is not None else 0 if currency in WHOLE else 3 if currency in MILS else 2
    cent, indian = Decimal(1).scaleb(-places), currency in ("INR", "BDT", "NPR", "PKR", "LKR") and signs == (".", ",")
    r = lambda v: v.quantize(cent, ROUND_HALF_UP)
    show = lambda v: money(v, places, signs, indian)
    exact = lambda v, least=0: money(v, max(least, -v.normalize().as_tuple().exponent if v % 1 else 0), signs, indian)  # as many digits as the number has
    esc = lambda x: "<br>".join(f"<bdi>{html.escape(line)}</bdi>" for line in str(x).splitlines())

    rows = fields(a.items, ("description", "qty", "unit_price"), a.columns)
    price_comma = decimal_comma([x.get(k) for _, x in rows for k in ("unit_price", "discount") if x.get(k)], rows.mark)
    count_comma = decimal_comma([x["qty"] for _, x in rows], rows.mark)
    groups = {}
    for n, row in rows:
        get = lambda k: row.get(k, "")
        if not get("description") and not get("unit_price"):
            continue
        try:
            qty, price, cut = number(get("qty") or "1", count_comma), number(get("unit_price"), price_comma), get("discount")
            cut_shown = "" if not cut else exact(number(cut)) + "%" if "%" in cut else show(number(cut, price_comma))
            cut = qty * price * number(cut) / 100 if "%" in cut else number(cut, price_comma) if cut else Decimal(0)
            tax = rates(get("tax")) if get("tax") else a.tax
        except InvalidOperation:
            sys.exit(f"error: line {n}: cannot read qty, unit_price, discount or tax")
        last = next(reversed(groups), None)
        key = get("number") or (last if "number" in row and last else a.number or "")
        groups.setdefault(key, []).append((row, qty, price, cut_shown, r(qty * price - cut), tax))
    if not groups:
        sys.exit("error: no lines in the file")
    names = (a.tax_name or words["tax"]).split("+")
    logo = ""
    if a.logo:
        kind = {"png": "png", "jpg": "jpeg", "jpeg": "jpeg", "svg": "svg+xml"}.get(a.logo.lower().rpartition(".")[2]) or sys.exit("error: the logo must be a PNG, JPEG or SVG file")
        logo = f'<img alt="" src="data:image/{kind};base64,{base64.b64encode(Path(a.logo).read_bytes()).decode()}">'
    pages, seller = [], text(a.seller)
    for key, lines in groups.items():
        first = lambda k, other: next((x[0][k] for x in lines if x[0].get(k)), other)
        due = first("due", a.due) or ""
        if re.fullmatch(r"\d{1,3}", due):
            try:
                due = str(date.fromisoformat(a.date) + timedelta(int(due)))
            except ValueError:
                sys.exit("error: write --date like 2027-01-05 when --due is a number of days")
        net, by_rate = sum(x[4] for x in lines), defaultdict(Decimal)
        cut = Decimal(0) if not a.discount else r(net * number(a.discount) / 100) if "%" in a.discount else number(a.discount)
        for x in lines:
            by_rate[x[5]] += x[4]
        left = cut
        for i, k in enumerate(sorted(by_rate, key=lambda k: by_rate[k])):  # a discount on everything is shared out among the rates
            share = left if i == len(by_rate) - 1 else r(cut * by_rate[k] / net) if net else Decimal(0)
            by_rate[k] -= share
            left -= share
        taxes = [(names[i] if i < len(names) else names[0], x, v, r(v * x / (100 + sum(k) if a.tax_included else 100))) for k, v in sorted(by_rate.items()) for i, x in enumerate(k)]
        tax = sum(t for *_, t in taxes)
        total = net - cut + (0 if a.tax_included else tax)
        paid = total if a.kind == "receipt" and not a.paid else a.paid
        cuts, several = any(x[3] for x in lines), len({x[5] for x in lines}) > 1
        head = [(words["description"], ""), (words["qty"], "n"), (words["price"], "n")] + [(words["discount"], "n")] * cuts + [("+".join(names), "n")] * several + [(f"{words['amount']} ({currency})", "n")]
        cells = [[esc(x[0]["description"]), f"<bdi>{exact(x[1])} {html.escape(x[0].get('unit', ''))}</bdi>".replace(" </bdi>", "</bdi>"), exact(x[2], places)] + [x[3]] * cuts + ["+".join(exact(t) for t in x[5]) + "%" if x[5] else "0%"] * several + [show(x[4])] for x in lines]
        sums = [(words["subtotal"], show(net), "")] if taxes or cut else []
        sums += [(words["discount"] + (f" {exact(number(a.discount))}%" if "%" in a.discount else ""), show(-cut), "")] if cut else []
        shown = [(f"{name} {exact(rate)}%" + (f" ({show(v)})" if several else ""), show(t), "") for name, rate, v, t in taxes]
        big = (words["total"], f"{show(total)} {currency}", "big")
        sums += [big, *shown] if a.tax_included else [*shown, big]
        sums += [(words["paid"], show(-paid), ""), (words["open"], f"{show(total - paid)} {currency}", "big")] if paid else []
        meta = [(words["number"], key), (words["date"], a.date), (words["due"], due)]
        block = lambda title, those: f"<div><h2>{esc(title)}</h2>{''.join(f'<p>{esc(x)}</p>' for x in those)}</div>" if those else ""
        pages.append(f"<article>\n<header><div><h1>{esc(a.title or words[a.kind])}</h1><dl>{''.join(f'<dt>{esc(k)}</dt><dd>{esc(v)}</dd>' for k, v in meta if v)}</dl></div>{logo}</header>\n"
                     f"<div class=\"who\">{block(words['from'], seller)}{block(words['to'], text(first('buyer', a.buyer)))}</div>\n"
                     f"<table><thead><tr>{''.join(f'<th class={c or chr(34) * 2}>{esc(h)}</th>' for h, c in head)}</tr></thead><tbody>\n"
                     + "\n".join("<tr>" + "".join(f"<td{' class=n' if c else ''}>{v}</td>" for v, (_, c) in zip(row, head)) + "</tr>" for row in cells)
                     + "\n</tbody></table>\n<table class=\"sum\"><tbody>" + "".join(f"<tr{' class=big' if c else ''}><td>{esc(k)}</td><td class=n><bdi>{v}</bdi></td></tr>" for k, v, c in sums) + "</tbody></table>\n"
                     f"<div class=\"end\">{block(words['payment'], text(a.payment))}{block(words['notes'], text(a.notes))}</div>\n</article>")
        print(f"{key or words[a.kind]}: {len(lines)} lines, net {show(net - cut - (tax if a.tax_included else 0))}, tax {show(tax)}, total {show(total)} {currency}")
        missing = [k for k, v in (("number", key), ("seller", seller), ("buyer", text(first("buyer", a.buyer)))) if not v]
        if missing and a.kind != "quote":
            print(f"check  {', '.join(missing)} is missing")
    whole = PAGE
    for k, v in (("@LANG@", html.escape(lang)), ("@DIR@", "rtl" if base in RTL else "ltr"), ("@TITLE@", html.escape(f"{a.title or words[a.kind]} {next(iter(groups))}".strip())), ("@PAPER@", a.paper), ("@COLOR@", a.color), ("@BODY@", "\n".join(pages))):
        whole = whole.replace(k, v)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(whole)
    print(f"written to {a.out}; money has {places} digits after the decimal sign (--decimals changes that)")


if __name__ == "__main__":
    main()
