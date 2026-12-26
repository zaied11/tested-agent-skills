#!/usr/bin/env python3
"""Say what is written inside a QR code, before anybody opens a link, signs in or pays.

  python qr_explain.py "https://example.com/menu"      the text a scanner app shows
  python qr_explain.py code.txt                        the same from a file, for codes with several lines
  python qr_explain.py --image photo.png               reads the picture; needs: pip install opencv-python-headless

Exit code: 0 no warning, 1 something in the code is broken or looks like a trick. Nothing is opened or sent.
"""
import argparse
import base64
import binascii
import ipaddress
import json
import lzma
import os
import re
import sys
import unicodedata
from decimal import Decimal
from urllib.parse import parse_qsl, unquote, urlsplit

sys.stdout.reconfigure(encoding="utf-8")
CURRENCY = dict(re.findall(r"(\d{3})([A-Z]{3})", """
008ALL012DZD032ARS036AUD044BSD048BHD050BDT051AMD052BBD060BMD064BTN068BOB072BWP084BZD090SBD096BND104MMK108BIF116KHR124CAD132CVE136KYD144LKR152CLP156CNY170COP174KMF188CRC192CUP203CZK208DKK214DOP222SVC230ETB
232ERN238FKP242FJD262DJF270GMD292GIP320GTQ324GNF328GYD332HTG340HNL344HKD348HUF352ISK356INR360IDR364IRR368IQD376ILS388JMD392JPY398KZT400JOD404KES408KPW410KRW414KWD417KGS418LAK422LBP426LSL430LRD434LYD446MOP
454MWK458MYR462MVR480MUR484MXN496MNT498MDL504MAD512OMR516NAD524NPR533AWG548VUV554NZD558NIO566NGN578NOK586PKR590PAB598PGK600PYG604PEN608PHP634QAR643RUB646RWF654SHP682SAR690SCR702SGD704VND706SOS710ZAR728SSP
748SZL752SEK756CHF760SYP764THB776TOP780TTD784AED788TND800UGX807MKD818EGP826GBP834TZS840USD858UYU860UZS882WST886YER901TWD924ZWG925SLE928VES929MRU930STN933BYN934TMT936GHS938SDG941RSD943MZN944AZN946RON949TRY
950XAF951XCD952XOF953XPF967ZMW968SRD969MGA971AFN972TJS973AOA976CDF977BAM978EUR980UAH981GEL985PLN986BRL"""))
NETWORKS = {"br.gov.bcb.pix": "Pix, Brazil", "a000000677010111": "PromptPay, Thailand", "a000000677010112": "PromptPay, Thailand", "a000000677010114": "PromptPay, Thailand", "a000000727": "VietQR, Vietnam", "sg.paynow": "PayNow, Singapore",
            "sg.sgqr": "SGQR, Singapore", "id.co.qris.www": "QRIS, Indonesia", "a0000006150001": "DuitNow, Malaysia", "hk.com.hkicl": "FPS, Hong Kong", "com.p2pqrpay": "QR Ph, Philippines", "ph.ppmi.p2m": "QR Ph, Philippines",
            "a000000524": "Bharat QR, India", "jp.or.paymentsjapan": "JPQR, Japan"}
INSIDE = {"Pix": {"01": "Pix key", "02": "message", "25": "amount comes from"}, "PromptPay": {"01": "phone", "02": "ID or tax number", "03": "wallet"}, "PayNow": {"02": "receiver"}, "FPS": {"02": "FPS number", "03": "phone", "04": "email"},
          "Bharat": {"01": "UPI ID"}, "QRIS": {"02": "merchant number"}}
SHORT = set("bit.ly t.co tinyurl.com goo.gl ow.ly is.gd buff.ly cutt.ly rebrand.ly shorturl.at t.ly rb.gy tiny.cc s.id qrco.de qr.ae lnkd.in v.gd bl.ink me-qr.com me2.do vk.cc clck.ru u.to".split())
HOSTED = set("""github.io gitlab.io pages.dev workers.dev web.app firebaseapp.com netlify.app vercel.app herokuapp.com onrender.com glitch.me replit.app blogspot.com wordpress.com weebly.com wixsite.com webflow.io godaddysites.com
square.site carrd.co notion.site myshopify.com ngrok.io ngrok-free.app trycloudflare.com r2.dev azurewebsites.net amazonaws.com appspot.com surge.sh forms.gle typeform.com jotform.com linktr.ee sharepoint.com
sites.google.com docs.google.com drive.google.com forms.office.com""".split())
BRANDS = set("""paypal google amazon microsoft netflix facebook instagram whatsapp telegram apple icloud linkedin tiktok ebay aliexpress alibaba shopee lazada mercadolibre mercadopago binance coinbase metamask revolut dhl fedex usps
mastercard airbnb spotify steamcommunity roblox paytm phonepe alipay wechat sberbank santander""".split())
SECOND = set("co com net org gov edu ac or ne go gob gouv nic mil ltd plc sch gen web info nom in id res firm".split())
TWINS = str.maketrans("аеорсухіјѕһԁԛԝӏοιαντκρυνмтвн", "aeopcyxijshdqwloiavtkpuvmtbh")
NEAR = [ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "127.0.0.0/8", "169.254.0.0/16", "fc00::/7", "fe80::/10", "::1/128")]
FAKE = str.maketrans("013457", "oleast")
ZATCA = {1: "seller", 2: "VAT number", 3: "time", 4: "total with VAT", 5: "VAT", 6: "invoice hash", 7: "signature", 8: "public key", 9: "ZATCA stamp"}
RECEIPTS = [  # codes on receipts and invoices: what it is, the form, what the groups mean
    ("a receipt, Russia", r"t=(\d{8}T\d{4,6})&s=([\d.]+)&fn=(\d+)&i=(\d+)&fp=(\d+)&n=\d", ("time", "amount in RUB", "cash register", "receipt number", "tax mark")),
    ("a receipt, Austria", r"_R1-AT\d+_([^_]*)_([^_]*)_([^_]*)_([^_]*)_([^_]*)_([^_]*)_([^_]*)_([^_]*)_.*", ("cash register", "receipt number", "time", "EUR at 20 %", "EUR at 10 %", "EUR at 13 %", "EUR at 0 %", "EUR at 19 %")),
    ("a receipt, Germany", r"V0;([^;]*);[^;]*;Beleg\^([^^;]*)\^([^;]*);(\d*);\d*;([^;]*);.*", ("cash register", "EUR per tax rate (19, 7, 10.7, 5.5, 0 %)", "paid", "receipt number", "time")),
    ("an invoice, China (fapiao)", r"01,\d{2},(\d{0,12}),(\d{8,20}),([\d.]*),(\d{8}),([^,]*),.*", ("invoice code", "invoice number", "amount in CNY", "date", "check code")),
]
SIGN_IN = r"sgnl://linkdevice|tg://login|whatsapp://linkdevice|fido:/|\d@[\w+/=]{16,},|https://(discord(app)?\.com/ra/|s\.team/q/|line\.me/r/au/lgn|wa\.me/settings/linked_devices|accounts\.google\.com/.*(device|qr))"


class Report:
    def __init__(self):
        self.kind, self.fields, self.warn, self.note = "", [], [], []

    def add(self, name, value):
        if value not in (None, ""):
            self.fields.append((name, str(value)))


def base64_bytes(s):
    s = re.sub(r"\s", "", s).replace("-", "+").replace("_", "/")
    return base64.b64decode(s + "=" * (-len(s) % 4), validate=True)


def named(raw):
    """The encoding that some payment codes name at their beginning."""
    if raw.startswith(b"UPNQR"):
        return "iso8859-2"
    if m := re.match(rb"BCD\r?\n\d{3}\r?\n([1-8])\r?\n(\w*)", raw):
        parts = ("", "utf-8", "cp1251") if m[2] in (b"UCT", b"ICT", b"XCT") else ("", "utf-8", "latin-1", *(f"iso8859-{n}" for n in (2, 4, 5, 7, 10, 15)))
        return parts[int(m[1])] if int(m[1]) < len(parts) else "utf-8"
    m = re.match(rb"ST0001([123])", raw)
    return {b"1": "cp1251", b"2": "utf-8", b"3": "koi8-r"}[m[1]] if m else None


def mod97(s):
    s = re.sub(r"\s", "", s).upper()
    return s.isalnum() and s.isascii() and int("".join(str(int(c, 36)) for c in s[4:] + s[:4])) % 97 == 1


def iban(s, r, name="IBAN"):
    r.add(name, s)
    if not re.fullmatch(r"[A-Z]{2}\d{2}[A-Z0-9]{11,30}", re.sub(r"\s", "", s).upper()) or not mod97(s):
        r.warn.append("the check digits of the account do not match, so at least one character is wrong")


def money(text, currency, r):
    """The amount as it stands, or a warning."""
    text = text.removeprefix(currency)
    if not re.fullmatch(r"\d{1,12}([.,]\d*)?", text):
        r.warn.append(f"the amount {text!r} is not readable")
    r.add("amount", f"{currency} {text}")


def swiss_digit(s):
    """The check digit of the 27-digit Swiss reference: modulo 10, recursive."""
    s, table, carry = re.sub(r"\s", "", s), (0, 9, 4, 6, 8, 2, 7, 1, 3, 5), 0
    if not re.fullmatch(r"\d{27}", s):
        return False
    for c in s[:-1]:
        carry = table[(carry + int(c)) % 10]
    return (10 - carry) % 10 == int(s[-1])


def link(text, r):
    r.kind = "a link"
    text, *rest = text.split(None, 1)
    r.add("address", text if len(text) < 200 else text[:200] + "...")
    r.add("more text", *rest or [""])
    try:
        u = urlsplit(text)
        host, port = (u.hostname or "").rstrip("."), u.port
    except ValueError:
        host = ""
    if not host:
        r.warn.append("the address is not written correctly")
        return
    if "@" in u.netloc:
        r.warn.append(f"the part before @ is only decoration; the link really goes to {host}")
    if re.fullmatch(r"(0x[0-9a-f]+|\d+)(\.(0x[0-9a-f]+|\d+))*", host) or ":" in host or "." not in host or host.endswith((".local", ".lan", ".home")):
        try:
            near = any(ipaddress.ip_address(host) in n for n in NEAR)
        except ValueError:
            near = not host[0].isdigit()
        if near:
            r.add("leads to", "a device in the network you are in, such as a router, a printer or a camera")
        else:
            r.warn.append("the address is a bare number and names no website")
        return
    labels = host.split(".")
    owner = ".".join(labels[-3:] if len(labels) > 2 and len(labels[-1]) == 2 and labels[-2] in SECOND else labels[-2:])
    front, name = labels[:-owner.count(".") - 1], owner.split(".")[0]
    try:
        shown = [x.encode().decode("idna") if x.startswith("xn--") else x for x in labels]
    except UnicodeError:
        shown = labels
    r.add("belongs to", owner)
    if not "".join(shown).isascii():
        r.add("shown as", ".".join(shown))
        name = shown[len(front)]
        for x in shown:
            if len({unicodedata.name(c, "?").split()[0] for c in x if c.isalpha()} & {"LATIN", "CYRILLIC", "GREEK"}) > 1:
                r.warn.append(f"{x!r} mixes letters of different alphabets that look alike")
    plain = "".join(c for c in unicodedata.normalize("NFD", name.casefold().translate(TWINS)) if not unicodedata.combining(c)).translate(FAKE).replace("rn", "m").replace("vv", "w")
    single = lambda x: re.sub(r"(.)\1+", r"\1", x) if len(x) > 5 else x
    real = next((b for b in sorted(BRANDS) if name != b and (plain == b or single(plain) == single(b))), None)
    if real:
        r.warn.append(f"{name!r} is written to look like {real!r}")
    elif found := next((i for i, x in enumerate(front) if x in BRANDS and x not in owner), None) if front else None:
        r.warn.append(f"{front[found]!r} stands only in front; the site belongs to {owner}")
    elif front and front[0] in BRANDS and front[0] not in owner:
        (r.warn if len(front) > 1 else r.note).append(f"{front[0]!r} stands only in front; the site belongs to {owner}")
    elif set(name.split("-")) & BRANDS and "-" in name:
        r.note.append(f"anybody can register a name such as {owner}; compare it with the address you know from {(set(name.split('-')) & BRANDS).pop()!r}")
    if owner in SHORT:
        r.note.append("a short link hides where it goes. Ask for the full address, or look at a preview before you open it")
    if owner in HOSTED or host in HOSTED:
        r.note.append(f"anybody can publish a page at {host if host in HOSTED else owner}, so the name does not tell who made it")
    if u.scheme.lower() == "http":
        r.note.append("http, not https: what you type on that page can be read on the way")
    if port and port not in (80, 443):
        r.note.append(f"unusual port {port}")
    if re.search(r"\.(apk|xapk|exe|msi|dmg|pkg|bat|cmd|scr|jar|ps1|vbs|mobileconfig)$", u.path, re.I):
        r.warn.append(f"it downloads a program or a profile ({u.path.rsplit('/', 1)[-1]})")
    query = dict(parse_qsl(u.query))
    if inner := next((v for v in query.values() if re.match("https?://", v)), None):
        r.note.append(f"it passes you on to {inner[:120]}")
    if host in ("wa.me", "api.whatsapp.com") and (number := re.sub(r"\D", "", u.path) or query.get("phone")):
        r.add("opens a chat with", "+" + number.lstrip("+"))
        r.add("text ready to send", query.get("text"))
    if m := re.search(r"/01/(\d{8}|\d{12,14})(?=/|$)", u.path):
        digits = m[1].zfill(14)
        r.add("product number", m[1])
        for part, title in (("10", "batch"), ("21", "serial number"), ("17", "use by"), ("15", "best before")):
            found = re.search(rf"/{part}/([^/]+)", u.path)
            r.add(title, found[1] if found else query.get(part))
        if sum(int(c) * (3 if i % 2 == 0 else 1) for i, c in enumerate(digits)) % 10:
            r.warn.append("the check digit of the product number does not match")
    if owner in ("afip.gob.ar", "arca.gob.ar") and "p" in query:
        try:
            data = json.loads(base64_bytes(query["p"]))
            r.kind = "an invoice, Argentina"
            for k, title in (("fecha", "date"), ("cuit", "seller's tax number"), ("ptoVta", "point of sale"), ("nroCmp", "invoice number"), ("importe", "amount"), ("moneda", "currency")):
                r.add(title, data.get(k))
        except (ValueError, AttributeError):
            r.warn.append("the invoice data inside is damaged")
    if re.search(r"/QkNE[\w-]{40,}=*$", u.path):  # BCD in Base64
        try:
            raw = base64_bytes(u.path.rsplit("/", 1)[1])
            sepa(raw.decode(named(raw) or "utf-8").splitlines(), r)
        except ValueError:
            r.warn.append("the payment inside is damaged")


def escaped(text):
    return [(m[1].upper(), re.sub(r"\\(.)", r"\1", m[2])) for m in re.finditer(r"([A-Za-z-]+):((?:\\.|[^;\\])*);", text + ";")]


def wifi(text, r):
    r.kind, get = "a Wi-Fi network", dict(escaped(text[5:]))
    kind = get.get("T") or "nopass"
    r.add("name", get.get("S"))
    r.add("password", get.get("P") or "none")
    r.add("security", "none" if kind.lower() == "nopass" else kind)
    if not get.get("S"):
        r.warn.append("the name of the network is missing")
    if kind.lower() == "nopass":
        r.note.append("an open network: others nearby can read what is not encrypted")
    if kind.upper() == "WEP":
        r.note.append("WEP is an old protection that is easy to break")


def contact(text, r):
    r.kind = "a contact card"
    if text.upper().startswith("MECARD:"):
        pairs = escaped(text[7:])
    else:
        lines = [x for x in re.sub(r"\r?\n[ \t]", "", text).splitlines() if ":" in x]
        pairs = [(re.split("[;:]", x)[0].upper().split(".")[-1], re.sub(r"\\(.)", lambda m: " " if m[1] in "nN" else m[1], x.split(":", 1)[1])) for x in lines]
    names = {"FN": "name", "N": "name", "TEL": "phone", "EMAIL": "email", "ORG": "company", "TITLE": "job", "URL": "website", "ADR": "address", "BDAY": "birthday", "NOTE": "note"}
    full = any(k == "FN" for k, _ in pairs)
    for k, v in pairs:
        if k in names and not (k == "N" and full) and v.strip("; ,"):
            r.add(names[k], re.sub(r"[;,]+", ", ", v).strip(", ") if k in ("N", "ADR") else v)


def event(text, r):
    r.kind = "a calendar event"
    for k, name in (("SUMMARY", "title"), ("DTSTART", "starts"), ("DTEND", "ends"), ("LOCATION", "place"), ("DESCRIPTION", "note")):
        if m := re.search(rf"(?m)^{k}[^:\r\n]*:(.*)$", text):
            r.add(name, re.sub(r"\\(.)", lambda x: " " if x[1] in "nN" else x[1], m[1].strip()))


def message(kind, rest, r):
    """tel, sms, smsto, mailto, matmsg."""
    if kind == "matmsg":
        r.kind, get = "an email", dict(escaped(rest))
        for k, title in (("TO", "to"), ("SUB", "subject"), ("BODY", "text")):
            r.add(title, get.get(k))
        return
    to, _, query = rest.partition("?")
    if kind.startswith("sms") and ":" in to:
        to, _, body = to.partition(":")
        query = ""
    else:
        body = None
    get = {k.lower(): v for k, v in parse_qsl(query)}
    r.kind = {"tel": "a phone number", "mailto": "an email"}.get(kind, "a text message")
    r.add("to", unquote(to))
    r.add("subject", get.get("subject"))
    r.add("text", body or get.get("body"))
    if kind != "mailto":
        r.note.append("some numbers cost extra; look at the first digits before you call or send")
        if re.search("[*#]", unquote(to)):
            r.warn.append("codes with * or # change settings of the phone, such as call forwarding")


def sepa(lines, r):
    """The code of the European Payments Council, and the one of Ukraine that was made after it."""
    lines = [x.strip() for x in lines] + [""] * (15 - len(lines))
    version, code, bic, name, account, amount = lines[1], *lines[3:8]
    ukraine = code in ("UCT", "ICT", "XCT")
    r.kind = "a bank transfer, Ukraine" if ukraine else "a bank transfer in euros (SEPA)"
    r.add("to", name)
    iban(account, r)
    r.add("BIC", bic)
    if amount:
        money(amount, amount[:3], r)
    for i, title in ((8, "receiver's code"), (10, "reference"), (11, "message"), (14, "valid until")) if ukraine else ((9, "reference"), (10, "message"), (11, "info")):
        r.add(title, lines[i])
    if not ukraine and (version not in ("001", "002") or code not in ("SCT", "INST")):
        r.warn.append("the header is not that of a SEPA transfer")
    if not name or not ukraine and len(name) > 70:
        r.warn.append("the name of the receiver is missing or longer than 70 letters")
    if not ukraine and amount and not amount.startswith("EUR"):
        r.warn.append("a SEPA transfer is always in euros")


def swiss(lines, r):
    r.kind = "a Swiss QR bill"
    lines = [x.strip() for x in lines] + [""] * (31 - len(lines))
    account = re.sub(r"\s", "", lines[3])
    r.add("to", lines[5])
    r.add("address", ", ".join(x for x in (" ".join(filter(None, lines[6:8])), " ".join(filter(None, lines[8:10])), lines[10]) if x))
    iban(account, r)
    if lines[18]:
        money(lines[18], lines[19], r)
    else:
        r.add("amount", f"{lines[19]} open: you fill it in")
    r.add("from", lines[21])
    kind, reference = lines[27], re.sub(r"\s", "", lines[28])
    r.add("reference", reference)
    r.add("message", lines[29])
    special = account[4:9].isdigit() and 30000 <= int(account[4:9]) <= 31999
    if account[:2] not in ("CH", "LI") or len(account) != 21:
        r.warn.append("the account is not a Swiss or Liechtenstein IBAN")
    if lines[19] not in ("CHF", "EUR"):
        r.warn.append("the currency must be CHF or EUR")
    if lines[30] != "EPD":
        r.warn.append("the end mark EPD is not where it belongs, so a line is missing or too many")
    if kind == "QRR" and not swiss_digit(reference) or kind == "SCOR" and not (reference.startswith("RF") and mod97(reference)):
        r.warn.append("the check digit of the reference does not match")
    if kind not in ("QRR", "SCOR", "NON") or special != (kind == "QRR") or kind == "NON" and reference:
        r.warn.append("the kind of account and the kind of reference do not belong together")


def pieces(text):
    """The parts of an EMV code as [(tag, value)]: two digits for the tag, two for the length. None when the lengths do not fit."""
    out, i = [], 0
    while i < len(text):
        if not re.fullmatch(r"\d{4}", text[i:i + 4], re.A) or i + 4 + int(text[i + 2:i + 4]) > len(text):
            return None
        out.append((text[i:i + 2], text[i + 4:i + 4 + int(text[i + 2:i + 4])]))
        i += 4 + int(text[i + 2:i + 4])
    return out


def merchant(text, r):
    r.kind = "a payment code of a shop or a person"
    tags = pieces(text)
    if tags is None:  # a few makers count bytes, not letters
        try:
            tags = [(k, v.encode("latin-1").decode("utf-8")) for k, v in pieces(text.encode("utf-8").decode("latin-1")) or []]
        except UnicodeError:
            tags = None
    if not tags:
        r.warn.append("the code is cut off or damaged: the lengths inside do not fit")
        return
    get = dict(tags)
    for tag, value in tags:
        if tag in ("02", "03", "04", "05", "15", "16"):
            r.add("payment system", {"02": "Visa", "03": "Visa", "04": "Mastercard", "05": "Mastercard"}.get(tag, "UnionPay"))
        inside = dict(pieces(value) or []) if "26" <= tag <= "51" else {}
        if not inside.get("00"):
            continue
        network = NETWORKS.get(inside["00"].lower())
        r.add("payment system" if "@" not in inside["00"] else "account", network or inside["00"])
        if inside["00"].upper() == "A000000677010112":
            for k, title in (("01", "biller"), ("02", "reference 1"), ("03", "reference 2")):
                r.add(title, inside.get(k))
        elif network and network.startswith("VietQR"):
            bank = dict(pieces(inside.get("01", "")) or [])
            r.add("bank number", bank.get("00"))
            r.add("account", bank.get("01"))
        elif network:
            for k, title in INSIDE.get(network.split()[0].strip(","), {}).items():
                r.add(title, re.sub("^00(66|65|60)", r"+\1 ", inside.get(k, "")) if title == "phone" else inside.get(k))
    currency = CURRENCY.get(get.get("53", ""), get.get("53", ""))
    local = dict(pieces(get.get("64", "")) or [])
    r.add("name in the code", get.get("59", "") + (f" ({local['01']})" if local.get("01") else ""))
    r.add("city", get.get("60"))
    r.add("country", get.get("58"))
    if get.get("54"):
        money(get["54"], currency, r)
    else:
        r.add("amount", f"{currency} open: you fill it in".strip())
        r.note.append("a code without an amount is used again and again, and a sticker with another code can be put over it. Compare the name your bank app shows")
    if get.get("55"):
        r.note.append("a tip or a fee is added to the amount" + ({"02": f": {get.get('56')}", "03": f": {get.get('57')} %"}.get(get["55"], "; you choose it")))
    more = dict(pieces(get.get("62", "")) or [])
    for k, title in (("01", "bill number"), ("05", "reference"), ("08", "purpose")):
        r.add(title, None if more.get(k) == "***" else more.get(k))
    if not re.fullmatch("6304[0-9A-Fa-f]{4}", text[-8:]):
        r.warn.append("the check sum at the end is missing")
    elif f"{binascii.crc_hqx(text[:-4].encode('utf-8'), 0xFFFF):04X}" != text[-4:].upper():
        r.warn.append("the check sum does not match, so the code was damaged or changed")


def upi(text, r):
    r.kind = "a UPI payment, India"
    q = {k.lower(): v for k, v in parse_qsl(urlsplit(text).query)}
    r.add("to", q.get("pn"))
    r.add("UPI ID", q.get("pa"))
    if q.get("am"):
        money(q["am"], q.get("cu", "INR"), r)
    else:
        r.add("amount", "INR open: you fill it in")
    r.add("message", q.get("tn"))
    r.add("reference", q.get("tr"))
    if not re.fullmatch(r"[\w.\-]{2,}@[A-Za-z0-9.\-]{2,}", q.get("pa", "")):
        r.warn.append("the UPI ID is missing or not written like name@bank")
    if text.lower().startswith("upi://mandate"):
        r.warn.append("this allows repeated payments, not a single one")
    r.note.append("nobody needs to scan a code or enter a PIN to receive money; whoever scans this pays")


def central_europe(text, r):
    """National codes for bank transfers: Czech Republic, Slovakia, Slovenia, Hungary, Poland, Serbia, Russia. False when it is none of them."""
    lines = [x.strip() for x in text.splitlines()]
    if text.startswith("SPD*"):
        r.kind = "a bank transfer, Czech Republic"
        get = dict(x.split(":", 1) for x in text.split("*")[2:] if ":" in x)
        r.add("to", unquote(get.get("RN", "")))
        iban(get.get("ACC", "").split("+")[0], r)
        if get.get("AM"):
            money(get["AM"], get.get("CC", "CZK"), r)
        for k, v in (("due", get.get("DT")), ("variable symbol", get.get("X-VS")), ("message", unquote(get.get("MSG", "")))):
            r.add(k, v)
    elif re.fullmatch("[0-9A-V]{60,}", text) and (raw := by_square(text)):
        r.kind = "a bank transfer, Slovakia (PAY by square)"
        part = raw + [""] * 20
        r.add("to", part[16])
        iban(part[12], r)
        r.add("BIC", part[13])
        if part[3]:
            money(part[3], part[4], r)
        for k, v in (("due", part[5]), ("variable symbol", part[6]), ("message", part[10])):
            r.add(k, v)
    elif lines[0] == "UPNQR" and len(lines) > 18:
        r.kind = "a bank transfer, Slovenia (UPN QR)"
        r.add("to", ", ".join(filter(None, lines[16:19])))
        iban(lines[14], r)
        money(f"{Decimal(lines[8] or 0) / 100:.2f}" if lines[8].isdigit() else lines[8], "EUR", r)
        for k, v in (("due", lines[13]), ("reference", lines[15]), ("message", lines[12]), ("from", lines[5])):
            r.add(k, v)
    elif lines[0] in ("HCT", "RTP") and len(lines) > 6:
        r.kind = "a bank transfer, Hungary" if lines[0] == "HCT" else "a request to pay, Hungary"
        lines += [""] * 17
        r.add("to" if lines[0] == "HCT" else "from", lines[4])
        iban(lines[5], r)
        if lines[6]:
            money(lines[6], "HUF", r)
        r.add("valid until", lines[7])
        r.add("message", lines[9])
    elif m := re.fullmatch(r"([^|]*)\|PL\|(\d{26})\|(\d*)\|([^|]*)\|([^|]*)(\|[^|]*){0,3}", text):
        r.kind = "a bank transfer, Poland"
        r.add("to", m[4])
        iban("PL" + m[2], r)
        if int(m[3] or 0):
            money(f"{Decimal(m[3]) / 100:.2f}", "PLN", r)
        r.add("message", m[5])
    elif text.startswith("K:PR|"):
        r.kind = "a bank transfer, Serbia"
        get = dict(x.split(":", 1) for x in text.split("|") if ":" in x)
        account = get.get("R", "")
        for k, v in (("to", re.sub(r"\s*\n\s*", ", ", get.get("N", ""))), ("account", account), ("amount", get.get("I")), ("message", get.get("S")), ("reference", get.get("RO"))):
            r.add(k, v)
        if not re.fullmatch(r"\d{18}", account) or int(account) % 97 != 1:
            r.warn.append("the check digits of the account do not match")
    elif re.match(r"ST0001[1-3].", text):
        r.kind = "a bill, Russia"
        get = {k.lower(): v for k, _, v in (x.partition("=") for x in text.split(text[7])[1:])}
        r.add("to", get.get("name"))
        r.add("account", get.get("personalacc"))
        r.add("bank", " ".join(filter(None, (get.get("bankname"), get.get("bic")))))
        if get.get("sum", "").isdigit():
            money(f"{Decimal(get['sum']) / 100:.2f}", "RUB", r)
        r.add("message", get.get("purpose"))
        if not re.fullmatch(r"\d{20}", get.get("personalacc", "")) or not re.fullmatch(r"\d{9}", get.get("bic", "")):
            r.warn.append("the account needs 20 digits and the bank number (BIC) 9")
    else:
        return False
    return True


def by_square(text):
    """The fields of a Slovak PAY by square code, or None."""
    bits = "".join(f"{int(c, 32):05b}" for c in text)
    raw = bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits) - 7, 8))
    try:
        unpack = lzma.LZMADecompressor(lzma.FORMAT_RAW, filters=[{"id": lzma.FILTER_LZMA1, "lc": 3, "lp": 0, "pb": 2, "dict_size": 1 << 17}])
        plain = unpack.decompress(raw[4:], int.from_bytes(raw[2:4], "little"))
    except lzma.LZMAError:
        return None
    return plain[4:].decode("utf-8", "replace").split("\t") if binascii.crc32(plain[4:]) == int.from_bytes(plain[:4], "little") else None


def zatca(text):
    """[(tag, value)] of a Saudi e-invoice, or None when the text is none."""
    try:
        data = base64.b64decode("".join(text.split()), validate=True)
    except ValueError:
        return None
    fields, i = [], 0
    while i < len(data):
        if i + 2 > len(data) or data[i] not in ZATCA or i + 2 + data[i + 1] > len(data):
            return None
        fields.append((data[i], data[i + 2:i + 2 + data[i + 1]]))
        i += 2 + data[i + 1]
    try:
        return [(t, v.decode("utf-8") if t <= 5 else v.hex()) for t, v in fields] or None
    except UnicodeDecodeError:
        return None


def invoice(text, r):
    """Receipts, invoices, tickets. False when it is none of them."""
    for kind, form, names in RECEIPTS:
        if m := re.fullmatch(form, text, re.S):
            r.kind = kind
            for k, v in zip(names, m.groups()):
                r.add(k, v)
            return True
    if re.match(r"A:\w+\*B:[^*]+\*C:", text):
        r.kind, get = "an invoice, Portugal", dict(x.split(":", 1) for x in text.split("*") if ":" in x)
        for k, title in (("A", "seller's tax number"), ("B", "buyer's tax number"), ("D", "kind of document"), ("F", "date"), ("G", "invoice number"), ("H", "ATCUD"), ("N", "tax in EUR"), ("O", "total in EUR")):
            r.add(title, get.get(k))
        return True
    if m := re.fullmatch(r"eyJ[\w-]+\.([\w-]+)\.[\w-]*", text):
        try:
            data = json.loads(base64_bytes(m[1]))
            inner = json.loads(data["data"]) if isinstance(data.get("data"), str) and data["data"].startswith("{") else data
        except (ValueError, AttributeError):
            return False
        r.kind = "an e-invoice, India (GST)" if "SellerGstin" in inner else "a signed pass or ticket"
        names = {"SellerGstin": "seller's tax number", "BuyerGstin": "buyer's tax number", "DocNo": "invoice number", "DocDt": "date", "TotInvVal": "total in INR", "ItemCnt": "items"}
        for k, v in inner.items():
            if names.get(k) or "SellerGstin" not in inner:
                r.add(names.get(k, k), str(v)[:200])
        r.note.append("the signature was not checked")
        return True
    if text.startswith("{"):
        try:
            data = json.loads(text)
        except ValueError:
            return False
        r.kind = "an e-invoice, Turkey" if "vkntckn" in data else "data for an app"
        names = {"vkntckn": "seller's tax number", "avkntckn": "buyer's tax number", "tarih": "date", "no": "invoice number", "odenecek": "total", "parabirimi": "currency", "hesaplanankdv": "tax"} if "vkntckn" in data else {}
        for k, v in data.items():
            if k in names or not names:
                r.add(names.get(k, k), str(v)[:200])
        return True
    if m := re.match(r"M[1-9]([A-Z/ .\-]{20})[E ]([A-Z0-9 ]{7})([A-Z]{3})([A-Z]{3})([A-Z0-9 ]{3})([0-9A-Z ]{5})(\d{3})(.)([0-9A-Z ]{4})", text):
        r.kind = "a boarding pass"
        for k, v in zip(("name", "booking code", "from", "to"), m.groups()):
            r.add(k, v.strip())
        r.add("flight", m[5].strip() + " " + m[6].strip().lstrip("0"))
        r.add("day of the year", int(m[7]))
        r.add("seat", m[9].strip().lstrip("0"))
        r.note.append("whoever has a picture of it can open the booking. Do not post it")
        return True
    if fields := zatca(text):
        r.kind = "an e-invoice, Saudi Arabia (ZATCA)"
        for t, v in fields:
            r.add(ZATCA[t], v if len(v) <= 60 else v[:57] + "...")
        if len({t for t, _ in fields} & {1, 2, 3, 4, 5}) < 5:
            r.warn.append("one of the five fields every invoice needs is missing")
        if not re.fullmatch(r"3\d{13}3", dict(fields).get(2, "")):
            r.note.append("a Saudi VAT number has 15 digits and starts and ends with 3")
        return True
    return False


def explain(text):
    r, text = Report(), text.strip().lstrip("\ufeff")
    low, first = text.lower(), text.splitlines()[0].strip()
    if re.match(SIGN_IN, low if "://" in low or low.startswith("fido") else text):
        r.kind = "a sign-in for another device"
        r.warn.append("whoever shows you this code gets into your account when you scan and confirm it. Do it only if you started the sign-in yourself, on your own device")
    elif re.match(r"https?://", low):
        link(text, r)
    elif re.match(r"www\.\S+\.\S+$|[\w-]+(\.[\w-]+)+/\S*$", low):
        link("https://" + text, r)
    elif low.startswith("wifi:"):
        wifi(text, r)
    elif low.startswith(("begin:vcard", "mecard:")):
        contact(text, r)
    elif low.startswith(("begin:vevent", "begin:vcalendar")):
        event(text, r)
    elif first == "BCD":
        sepa(text.splitlines(), r)
    elif first == "SPC":
        swiss(text.splitlines(), r)
    elif text.startswith("000201"):
        merchant(text, r)
    elif low.startswith("upi://"):
        upi(text, r)
    elif m := re.match(r"(tel|smsto|sms|mailto|matmsg):(.*)", text, re.I | re.S):
        message(m[1].lower(), m[2], r)
    elif m := re.match(r"geo:(-?[\d.]+),(-?[\d.]+)", low):
        r.kind = "a place on the map"
        r.add("latitude, longitude", f"{m[1]}, {m[2]}")
    elif low.startswith("otpauth"):
        r.kind = "the secret for sign-in codes"
        r.add("account", unquote(urlsplit(text).path.strip("/")))
        r.warn.append("whoever has this code can make your sign-in codes. Scan it only yourself, and give nobody a picture of it")
    elif low.startswith("lpa:1$"):
        r.kind = "an eSIM, a phone contract to install"
        r.add("server", text.split("$")[1])
        r.note.append("most such codes work only once. Show it to nobody before it is installed")
    elif m := re.match(r"(bitcoin|ethereum|litecoin|lightning|dogecoin|solana|tron|monero):([^?]*)", text, re.I):
        r.kind = "a payment in cryptocurrency"
        r.add("network", m[1].lower())
        r.add("to", m[2])
        r.add("amount", dict(parse_qsl(urlsplit(text).query)).get("amount"))
        r.note.append("such a payment cannot be taken back, and the address names nobody")
    elif re.fullmatch(r"bc1[a-z0-9]{25,62}|[13][a-km-zA-HJ-NP-Z1-9]{25,34}|0x[0-9a-fA-F]{40}|T[1-9A-HJ-NP-Za-km-z]{33}|lnbc[a-z0-9]{50,}", text):
        r.kind = "what looks like an address for cryptocurrency"
        r.add("address", text)
        r.note.append("such a payment cannot be taken back, and the address names nobody")
    elif text.startswith(("HC1:", "shc:/")):
        r.kind = "a health certificate"
        r.note.append("it holds a name, a birth date and health data. Do not share a picture of it")
    elif re.match(r"(javascript|data|file|vbscript):", low):
        r.kind = "a command for the browser"
        r.warn.append("no honest QR code needs this")
    elif re.match(r"[a-z][a-z0-9+.-]{1,30}:(//|/)", low):
        name = low.split(":")[0]
        r.kind = {"wxp": "a payment in WeChat, China", "weixin": "a link for WeChat", "alipays": "a link for Alipay"}.get(name, f"a link for an app that opens addresses starting with {name}:")
        r.add("address", text[:200])
        r.note.append("the code does not say which app that is. Ask who made it")
    elif central_europe(text, r) or invoice(text, r):
        pass
    elif re.fullmatch(r"(?=.*\d)(?=.*[A-Za-z])[\x21-\x7e]{21,}", text):
        r.kind = "data that only the app of the maker can read, such as a ticket, a member card or a sign-in"
        r.add("content", text if len(text) < 200 else text[:200] + "...")
        r.note.append("treat it like a key: do not share it before you know what it is")
    else:
        r.kind = "plain text"
        r.add("content", text if len(text) < 600 else text[:600] + "...")
    return r


def repair(data):
    """The text of a code. Old Japanese and Chinese codes come out of the library as if they were Western European."""
    try:
        text = data.decode("utf-8") if isinstance(data, bytes) else data
        raw = text.encode("latin-1")
    except UnicodeDecodeError:
        return data.decode(named(data) or "cp932", "replace")
    except UnicodeEncodeError:
        return text
    pairs = re.findall(rb"[\xa1-\xf7][\xa1-\xfe]", raw)
    code = named(raw) or ("cp932" if re.search(rb"[\x81-\x9f]", raw) else "gb2312" if pairs and all(p[0] <= 0xD7 for p in pairs) else "latin-1")
    try:
        return raw.decode(code)
    except UnicodeDecodeError:
        return text


def picture(path):
    """The texts of all codes in a picture."""
    try:
        import cv2
        import numpy
    except ImportError:
        sys.exit("error: reading a picture needs a library. Run: pip install opencv-python-headless. Or use a scanner app that shows the text without opening it")
    data = numpy.fromfile(path, dtype=numpy.uint8)
    image = cv2.imdecode(data, cv2.IMREAD_GRAYSCALE) if data.size else None
    if image is None:
        sys.exit("error: this is not a picture that can be read")
    readers = [cv2.QRCodeDetector()] + ([cv2.QRCodeDetectorAruco()] if hasattr(cv2, "QRCodeDetectorAruco") else [])
    for size in (1, 0.5, 2, 0.25):
        if not 40 < min(image.shape) * size or max(image.shape) * size > 6000:
            continue
        small = cv2.resize(image, None, fx=size, fy=size, interpolation=cv2.INTER_AREA if size < 1 else cv2.INTER_CUBIC) if size != 1 else image
        for view in (small, cv2.GaussianBlur(small, (0, 0), 1.2), 255 - small):
            for reader in readers:
                try:
                    texts = getattr(reader, "detectAndDecodeBytesMulti", reader.detectAndDecodeMulti)(view)[1]
                except (UnicodeDecodeError, cv2.error):
                    continue
                if found := [repair(t) for t in texts if t]:
                    return found
    sys.exit("error: no readable QR code found. Take the picture straight from the front, sharp, near and without glare")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("text", nargs="?", help="the text in the code, or a text file")
    p.add_argument("--image", help="a photo or screenshot of the code")
    a = p.parse_args()
    if not a.text and not a.image:
        p.error("give the text of the code, a text file, or --image")
    texts = picture(a.image) if a.image else [open(a.text, encoding="utf-8-sig", newline="").read() if len(a.text) < 250 and os.path.isfile(a.text) else a.text]
    bad = 0
    for n, text in enumerate(texts):
        if not text.strip():
            sys.exit("error: there is no text")
        r = explain(text)
        bad += bool(r.warn)
        print(("\n" if n else "") + f"This code holds {r.kind}.")
        width = max((len(k) for k, _ in r.fields), default=0)
        for k, v in r.fields:
            print(f"  {k:{width}}  " + re.sub(r"\r?\n", "\n" + " " * (width + 4), v))
        for x in r.warn:
            print(f"WARNING  {x}")
        for x in r.note:
            print(f"careful  {x}")
        if not r.warn:
            print("Nothing in the code itself is broken. That does not prove who made it.")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
