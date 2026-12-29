"""The text edition for every country in directory/world: its tables are up to date, and whoever follows only what is written there gets what the programs and the databases say."""
import json
import random
import re
from datetime import date, datetime, timedelta, timezone

import pytest

from conftest import ROOT
from test_directory import load, program, rows

EDITION = ROOT / "directory" / "world"
SKILL = EDITION / "skills"
QR = ROOT / "more-pages" / "qr-code-content"  # kept beside the plugin
PAGES = {p.parent.name: p.read_text(encoding="utf-8") for p in [*SKILL.glob("*/SKILL.md"), QR / "SKILL.md"]}
UTC = timezone.utc


def book(skill, name):
    return ((QR if skill == QR.name else SKILL / skill) / "references" / f"{name}.md").read_text(encoding="utf-8")


def all_rows(text):
    """The rows of every table in a text, one list for each table."""
    return [rows(part) for part in re.findall(r"(?:^\|.*\n)+", text + "\n", re.M)]


@pytest.fixture(scope="module")
def generator():
    pytest.importorskip("babel")
    pytest.importorskip("tzdata")
    return load(ROOT / "make_world_tables.py")


def test_only_text_and_pictures():
    for f in (p for p in EDITION.rglob("*") if p.is_file()):
        data = f.read_bytes()
        assert len(data) < 256 * 1024, f
        if f.suffix != ".png":
            assert f.suffix in (".md", ".txt", ".json") or f.name == "LICENSE", f
            assert not data.startswith(b"#!") and b"\0" not in data and data.decode("utf-8"), f
    assert (EDITION / "LICENSE").read_bytes() == (ROOT / "LICENSE").read_bytes()
    about = json.loads((EDITION / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    for link in ("documentationUrl", "privacyPolicyUrl"):
        assert (ROOT / about[link].split("/blob/main/")[1]).exists(), link
    for name, page in PAGES.items():
        front = page.split("---\n")[1]
        assert re.findall(r"^(\w[\w-]*):", front, re.M) == ["name", "description"] and f"name: {name}\n" in front
        assert 80 <= len(re.search(r'description: "(.*)"', front)[1]) <= 260, name
        assert not re.search(r"scripts/|\brun\b|\bexecute\b", page), "the text edition has no programs and runs none"
        named = set(re.findall(r"`references/([^`]+)`", page)) | {x for f in (QR if name == QR.name else SKILL / name).glob("references/*.md") for x in re.findall(r"`([\w-]+\.md)`", f.read_text(encoding="utf-8"))}
        there = {f.name for f in (QR if name == QR.name else SKILL / name).glob("references/*")} - {"unicode-license.txt"}
        assert named == there, name
    text = (EDITION / "README.md").read_text(encoding="utf-8")
    assert set(re.findall(r"^- \*\*([\w-]+)\*\*: ", text, re.M)) == set(PAGES) - {QR.name}, "the README lists what is in the plugin"


def test_tables_are_up_to_date(generator):
    import babel
    import tzdata
    if (babel.__version__, tzdata.IANA_VERSION) != ("2.19.0", "2026f"):
        pytest.skip("another version of babel or tzdata")
    for name, text in generator.tables().items():
        assert (ROOT / name).read_text(encoding="utf-8") == text, "run: python make_world_tables.py"


class Clocks:
    """Finds an offset with nothing but the two pages of the skill time-zones."""

    def __init__(self):
        minutes = lambda x: (-1 if x[0] == "-" else 1) * (int(x[1:3]) * 60 + int(x[4:6]))
        self.places, self.rules = {}, {}
        for head, names in re.findall(r"^- \*\*(.*?)\*\*: (.*)$", book("time-zones", "time-zones"), re.M):
            found = re.fullmatch(r"(?:(\S+) until 7 November 2027, then )?(\S+) (?:all year|in January, (\S+) in July, rule (.+))", head)
            until, january, july, rule = found.groups()
            entry = (minutes(january), minutes(july or january), rule, minutes(until) if until else None)
            for n in names.split(", "):
                self.places.setdefault(n, []).append(entry)
        for r in all_rows(book("time-zones", "clock-changes"))[0]:
            when = lambda cell, y: None if cell == "no change" else datetime.strptime(f"{cell.split(' ', 1)[1]} {y}", "%d %B %H:%M %Y")
            self.rules[r[0]] = (r[1], {2027: [when(c, 2027) for c in r[2:4]], 2028: [when(c, 2028) for c in r[4:6]]})

    def offset(self, entry, local):
        """The offset in minutes at a local time. On the day of a change only the city of the rule is exact."""
        january, july, rule, until = entry
        if rule is None or local.year < 2027:
            return until if until is not None else january
        to_july, to_january = self.rules[rule][1][local.year]
        return july if (to_july is None or local >= to_july) and local < to_january else january


def test_written_steps_for_times(generator):
    clocks, rng, tried = Clocks(), random.Random(2027), 0
    places, _ = generator.zones()
    first, last = datetime(2026, 12, 26, tzinfo=UTC), datetime(2028, 12, 31, tzinfo=UTC)
    for zone, names in places.items():
        real = generator.ZoneInfo(zone)
        for name in names:
            entries = [clocks.places[k] for k in clocks.places if generator.plain(k) in (generator.plain(name), generator.plain(name + " most"))]
            assert entries, f"{name} is missing"
            assert len(entries[0]) == 1, f"{name} stands in two lines"
        entry = entries[0][0]
        days = {t.date() for y in (2027, 2028) for t in (clocks.rules[entry[2]][1][y] if entry[2] else ()) if t}
        for _ in range(300):
            utc = first + timedelta(minutes=rng.randrange(int((last - first).total_seconds() // 60)))
            local = utc.astimezone(real)
            if any(abs((local.date() - d).days) <= 1 for d in days) and clocks.rules[entry[2]][0] != zone.split("/")[-1].replace("_", " "):
                continue
            if local.fold:  # the hour that happens twice
                continue
            assert clocks.offset(entry, local.replace(tzinfo=None)) == local.utcoffset().total_seconds() / 60, (zone, local)
            tried += 1
    assert tried > 100_000
    for rule, (city, years) in clocks.rules.items():  # to the minute in the city that the page names
        zone = next(z for z in places if z.endswith("/" + city.replace(" ", "_")))
        entry = clocks.places[city][0]
        for y in years:
            for moment in filter(None, years[y]):
                for minutes in (-181, -121, -61, 61, 121, 181):
                    local = moment + timedelta(minutes=minutes)
                    assert clocks.offset(entry, local) == local.replace(tzinfo=generator.ZoneInfo(zone)).utcoffset().total_seconds() / 60, (rule, local)
    for r in all_rows(book("time-zones", "clock-changes"))[0]:  # the weekdays too
        for cell, y in zip(r[2:], (2027, 2027, 2028, 2028)):
            if cell != "no change":
                assert f"{datetime.strptime(f'{cell[4:-6]} {y}', '%d %B %Y'):%a}" == cell[:3]


def test_every_country_has_a_time(generator):
    from importlib import resources

    from babel import Locale
    names = {generator.plain(n) for line in re.findall(r"^- \*\*.*?\*\*: (.*)$", book("time-zones", "time-zones"), re.M) for n in line.split(", ")}
    english, of = Locale("en").territories, {}
    for line in (resources.files("tzdata") / "zoneinfo" / "zone.tab").read_text(encoding="utf-8").splitlines():
        if not line.startswith("#") and "Antarctica" not in line:
            code, _, zone = line.split("\t")[:3]
            of.setdefault(code, []).append(zone.split("/")[-1].replace("_", " "))
    for code, cities in of.items():
        assert generator.plain(english[code].replace("St. ", "Saint ")) in names or any(generator.plain(c) in names for c in cities), english[code]
    assert len(of) > 240


def test_examples_for_times(generator):
    page = PAGES["time-zones"]
    for day, hour, here, there, answer in (((2027, 3, 18), 16, "Africa/Casablanca", "America/Toronto", "12:00 on the same Thursday"), ((2027, 4, 5), 9, "America/Los_Angeles", "Pacific/Auckland", "04:00 on Tuesday, 6 April 2027")):
        t = datetime(*day, hour, tzinfo=generator.ZoneInfo(here))
        other = t.astimezone(generator.ZoneInfo(there))
        assert f"{t:%A}, {t.day} {t:%B %Y}, {t:%H:%M}" in page and answer in page and answer.startswith(f"{other:%H:%M}") and f"{other:%A}" in answer


def read_number(text):
    """The written rules for a number: the value, or None when both readings are possible."""
    text = "".join(str(int(c)) if c.isdecimal() else c for c in text)
    text = re.sub(r"[\s'’٬]", "", text).replace("٫", ".")
    signs = re.findall("[.,]", text)
    if not signs:
        return float(text)
    last = signs[-1]
    if len(set(signs)) == 2:
        mark = last
    elif len(signs) > 1:
        mark = None
    else:
        before, after = text.split(last)
        if len(after) == 3 and before not in ("", "0"):
            return None
        mark = last
    whole, _, part = text.rpartition(mark) if mark else (text, "", "")
    return float(re.sub("[.,]", "", whole) + "." + (part or "0"))


def test_written_rules_for_numbers():
    page, m = PAGES["numbers-dates-money"], load(ROOT / "shared" / "figures.py")
    [examples] = all_rows(page)
    for written, value, why in examples:
        assert read_number(written) == (None if value == "open" else float(value)), (written, why)
        if value != "open":
            assert float(m.number(written, written.count(",") == 1 and "." not in written)) == float(value)
    table = [r for r in rows(book("numbers-dates-money", "countries"))]
    assert len(table) > 240
    for r in table:
        for written in r[2].split(" or "):
            assert read_number(written) == 1234567.89, r
        numbers = [int(x) for x in re.findall(r"\d+", r[3])]
        y, a, b = numbers if len(str(numbers[0])) == 4 else (numbers[2], numbers[0], numbers[1])
        assert (y, {a, b}) == (2027, {12, 31}), r
    months_first = {r[0] for r in table if r[3].startswith("12/31")}
    assert "United States" in months_first and not months_first & {"Germany", "India", "Iraq", "Brazil", "United Kingdom", "Canada"}
    money = {r[0]: r[4] for r in table if r[0]}
    assert money["Bulgaria"] == "EUR 2" and money["Croatia"] == "EUR 2" and money["Japan"] == "JPY 0" and money["Kuwait"] == "KWD 3" and money["Chile"] == "CLP 0"


def test_short_forms_of_large_numbers(generator):
    names, short = all_rows(book("numbers-dates-money", "large-numbers"))
    text, form = book("numbers-dates-money", "large-numbers"), {r[0]: r[1:] for r in short}
    place = {"thousand": 0, "million": 1, "thousand million": 2, "million million": 3}
    for language, written, size in (("Spanish, Spain", "5 mil", "thousand"), ("Portuguese, Brazil", "5 mil", "thousand"), ("Czech", "5 mil.", "million"), ("Slovak", "5 mil.", "million"), ("Romanian", "5 mil.", "million"),
                                    ("Indonesian", "5 M", "thousand million"), ("English", "5B", "thousand million"), ("Turkish", "5 B", "thousand"), ("Spanish, Spain", "5 B", "million million"), ("English", "5T", "million million"),
                                    ("Vietnamese", "5 T", "thousand million"), ("Swedish", "5 bn", "million million"), ("Italian", "5 Bln", "million million"), ("Dutch", "5 bln.", "million million"), ("Polish", "5 bln", "million million"),
                                    ("English in India", "50L", "million"), ("English in India", "500Cr", "thousand million"), ("Japanese", "500万", "million"), ("Korean", "50억", "thousand million")):
        assert form[language][place[size]] == written, (language, written, form[language])
    assert len(short) == 35 and len(names) == 35 and sum(f"**{x}**" in text for x in ("mil", "mil.", "M", "B", "T", "bn", "bln", "lakh", "crore", "万", "亿")) == 11


def test_digits_and_calendars():
    digits, others, iran = all_rows(book("numbers-dates-money", "digits-and-calendars"))
    for r in digits:
        assert [int(c) for c in r[1:11]] == list(range(10)), r[0]
    for cells in others[:5]:
        year, sign, change, result = int(re.search(r"\d+", cells[0])[0]), *re.match(r"(minus|plus) (\d+): (\d+)", cells[2]).groups()
        assert year + (1 if sign == "plus" else -1) * int(change) == int(result), cells
    try:
        import jdatetime
    except ImportError:
        return
    for year, *firsts in iran:
        for month, first in enumerate(firsts, 1):
            assert jdatetime.date(int(year), month, 1).togregorian() == date.fromisoformat(first)


def test_forms_of_bank_numbers():
    m, rng = program("iban-check", "iban"), random.Random(97)
    table = rows(book("bank-details", "iban-by-country"))
    assert {r[2][:2] for r in table} == set(m.RULES)

    def rest(number):
        """The rest of a division by 97, piece by piece as on the page."""
        left, number = int(number[:9]) % 97, number[9:]
        while number:
            left, number = int(f"{left}{number[:7]}") % 97, number[7:]
        return left

    as_number = lambda s: "".join(str(int(c, 36)) for c in s[4:] + s[:4])
    letters, wrong = "ABCDEFGHIJKLMNOPQRSTUVWXYZ", 0
    for name, length, form in table:
        form = form.replace(" ", "")
        assert len(form) == int(length)
        for _ in range(60):
            body = "".join(rng.choice({"n": "0123456789", "a": letters, "c": letters + "0123456789"}[k]) for k in form[4:])
            number = f"{form[:2]}{98 - rest(as_number(f'{form[:2]}00{body}')):02}{body}"
            assert rest(as_number(number)) == 1 and m.check(number)[1] == "", (name, number)
            at = rng.randrange(4, len(number))
            other = number[:at] + rng.choice([d for d in "0123456789" if d != number[at]]) + number[at + 1:]
            wrong += bool(m.check(other)[1]) == (rest(as_number(other)) != 1 or not re.fullmatch("".join({"n": r"\d", "a": "[A-Z]"}.get(k, ".") for k in form[4:]), other[4:]))
    assert wrong == 60 * len(table)
    page, left = PAGES["bank-details"], None
    [example] = re.findall(r"`(DE89[\d ]+)`", page)
    assert as_number(example.replace(" ", "")) in page and m.check(example)[1] == ""
    for number, after in re.findall(r"(\d+)(?:, which)? leaves (\d+)", page.replace(", which leaves", " leaves")):
        assert int(number) % 97 == int(after)
        left = after
    assert left == "1"
    assert sum(int(d) * w for d, w in zip("021000021", (3, 7, 1) * 3)) == 30 and "021000021 it is 30" in page
    lengths = {r[0]: r[2] for r in rows(book("bank-details", "other-countries"))}
    assert "22 digits" in lengths["Argentina"] and "18 digits" in lengths["Mexico"] and not {r[0] for r in table} & (set(lengths) - {"Brazil"})


def test_cooking(generator):
    weights, oven, rounds, others = all_rows(book("cooking-measures", "weights-oven-pans"))
    for name, *cells in weights:
        us, metric, small, tablespoon, teaspoon = map(float, cells)
        for ml, grams in ((250, metric), (200, small), (15, tablespoon), (5, teaspoon)):
            assert abs(us * ml / 236.6 - grams) <= (2.5 if grams >= 100 else 0.5), name
    for celsius, fan, fahrenheit, _ in oven:
        assert abs((int(fahrenheit) - 32) / 1.8 - int(celsius)) <= 5 and int(celsius) - int(fan) == 20
    area = {r[0]: int(r[2]) for r in rounds}
    for name, size in area.items():
        assert abs(3.14159 * (int(name.split()[0]) / 2) ** 2 - size) < 1
    for name, size in others:
        a, b = map(int, re.search(r"(\d+) x (\d+) cm", name).groups())
        assert a * b == int(size)
    page, cup = PAGES["cooking-measures"], {r[0]: [float(x) for x in r[1:]] for r in weights}
    assert round(2.25 * cup["wheat flour"][0]) == 281 and round(0.75 * cup["white sugar"][0]) == 150 and cup["table salt"][4] == 6 and "= 281 g" in page and "= 150 g" in page
    assert 2 * cup["wheat flour"][2] == 210 and f"{area['28 cm']} cm² / {area['24 cm']} cm² = {area['28 cm'] / area['24 cm']:.2f}" in page and round(210 * 1.36) == 286


def test_paper():
    sizes, cut = all_rows(book("paper-and-photo-sizes", "sizes"))
    page, long = PAGES["paper-and-photo-sizes"], {r[0]: [float(x) for x in r[2].split(" x ")] for r in sizes}
    for name, mm, inches, *pixels in sizes:
        w, h = (float(x) for x in mm.split(" x "))
        for dpi, cell in zip((300, 200, 150), pixels):
            assert all(abs(a / 25.4 * dpi - int(b)) <= 0.51 for a, b in zip((w, h), cell.split(" x "))), name
    (short, side), (w, h) = long["A3"], (4032, 3024)
    assert f"4032 / {side} = {w / side:.0f} and 3024 / {short} = {h / short:.0f}" in page
    assert dict((r[0], r[1]) for r in cut)["4:3 (phones)"] == "6 %" == f"{100 * (1 - (4 / 3) / 2 ** .5):.0f} %"
    a4, letter = ((210, 297), (215.9, 279.4))
    assert f"{100 * min(letter[0] / a4[0], letter[1] / a4[1]):.0f} %, a page made for Letter on A4 at {100 * min(a4[0] / letter[0], a4[1] / letter[1]):.0f} %" in page
    assert round(3 / 25.4 * 300) == 35


def test_subtitles():
    m, page = program("subtitle-fixer", "fix_srt"), PAGES["subtitle-limits"]
    limits, longest = all_rows(book("subtitle-limits", "limits"))
    assert [(int(r[1]), int(r[2])) for r in limits] == [(20, 42)] + [p[1:] for p in reversed(m.PACE)]
    seconds = [1, 1.5, 2, 2.5, 3, 4, 5, 6, 7]
    for (name, speed, line, both), r in zip(limits, longest):
        assert [int(x) for x in r[1:]] == [min(int(int(speed) * s), 2 * int(line)) for s in seconds] and int(both) == 2 * int(line)
    long, short = re.findall(r'"([^"]{30,})"', page.split("## Example")[1])
    assert f"These are {m.visible(long)} characters" in page.replace("\n", " ") and f"has {m.visible(short)}." in page and m.visible(short) <= int(longest[0][3])
    assert m.problems([[10000, 12000, long]], 20, 42) and not m.problems([[10000, 12000, short]], 20, 42)


SAMPLES = {  # the beginning on the page: (a code, what the program says)
    "https://": ("https://example.com/menu", "a link"), "http://": ("http://example.com/menu", "a link"), "www.": ("www.example.com/menu", "a link"),
    "WIFI:": ("WIFI:T:WPA;S:Cafe Luna;P:good coffee;;", "a Wi-Fi network"), "BEGIN:VCARD": ("BEGIN:VCARD\nFN:Ana Silva\nEND:VCARD", "a contact card"), "MECARD:": ("MECARD:N:Silva,Ana;TEL:+351912345678;;", "a contact card"),
    "BEGIN:VEVENT": ("BEGIN:VEVENT\nSUMMARY:Fair\nEND:VEVENT", "a calendar event"), "BEGIN:VCALENDAR": ("BEGIN:VCALENDAR\nBEGIN:VEVENT\nSUMMARY:Fair\nEND:VEVENT\nEND:VCALENDAR", "a calendar event"),
    "tel:": ("tel:+4930123456", "a phone number"), "SMSTO:": ("SMSTO:+4930123456:Hello", "a text message"), "sms:": ("sms:+4930123456?body=Hi", "a text message"),
    "mailto:": ("mailto:info@example.com?subject=Hi", "an email"), "MATMSG:": ("MATMSG:TO:info@example.com;SUB:Hi;BODY:x;;", "an email"), "geo:": ("geo:30.0444,31.2357", "a place on the map"),
    "https://wa.me/": ("https://wa.me/4930123456?text=Hi", "a link"), "LPA:1$": ("LPA:1$smdp.example.com$ABC-123", "an eSIM"), "otpauth://": ("otpauth://totp/Shop:ana?secret=JBSWY3DPEHPK3PXP", "the secret for sign-in codes"),
    "https://discord.com/ra/": ("https://discord.com/ra/AbCdEf", "a sign-in"), "https://s.team/q/": ("https://s.team/q/1/123456789", "a sign-in"), "tg://login": ("tg://login?token=abc", "a sign-in"),
    "sgnl://linkdevice": ("sgnl://linkdevice?uuid=1", "a sign-in"), "FIDO:/": ("FIDO:/0123456789", "a sign-in"), "HC1:": ("HC1:6BFOXN", "a health certificate"), "shc:/": ("shc:/5676290952", "a health certificate"),
    "M1": ("M1SILVA/ANA           EABC123 LISMADTP 1024 075Y012A0001 100", "a boarding pass"), "https://id.gs1.org/01/": ("https://id.gs1.org/01/09506000134352/10/ABC123?17=271231", "a link"),
    "wxp://": ("wxp://f2f0AbCdEf123456", "a payment in WeChat"), "https://qr.alipay.com/": ("https://qr.alipay.com/fkx12345", "a link"),
    "upi://pay": ("upi://pay?pa=ravi@okbank&pn=Ravi&am=250", "a UPI payment"), "upi://mandate": ("upi://mandate?pa=ravi@okbank&pn=Ravi&am=250", "a UPI payment"), "000201": ("0002015802BR5909ANA SILVA6009SAO PAULO63041234", "a payment code"),
    "BCD": ("BCD\n002\n1\nSCT\n\nAna\nDE89370400440532013000\nEUR12.50", "a bank transfer in euros"), "SPC": ("SPC\n0200\n1\nCH4431999123000889012", "a Swiss QR bill"),
    "SPD*": ("SPD*1.0*ACC:CZ6508000000192000145399*AM:450.00*CC:CZK", "a bank transfer, Czech"), "UPNQR": ("\n".join(["UPNQR", *[""] * 4, "Ana", "", "", "00000001250", "", "", "OTHR", "Rent", "", "SI56020170014356205", "SI00", "Ana", "Ulica 1", "Ljubljana"]), "a bank transfer, Slovenia"),
    "HCT": ("HCT\n001\n1\nOTPVHUHB\nAna\nHU42117730161111101800000000\nHUF1000\n20270304120000+1\n\nRent", "a bank transfer, Hungary"), "RTP": ("RTP\n001\n1\nOTPVHUHB\nAna\nHU42117730161111101800000000\nHUF1000\n20270304120000+1\n\nRent", "a request to pay, Hungary"),
    "K:PR": ("K:PR|V:01|C:1|R:845000000040484987|N:JP EPS|I:RSD3596,13", "a bank transfer, Serbia"), "ST0001": ("ST00012|Name=OOO|PersonalAcc=40702810138250123017|BankName=B|BIC=044525225|Sum=100000", "a bill, Russia"),
    "|PL|": ("|PL|61109010140000071219812874|001250|Ana|Rent|||", "a bank transfer, Poland"),
    "javascript:": ("javascript:alert(1)", "a command"), "data:": ("data:text/html,x", "a command"), "file:": ("file:///x", "a command"),
    "t=20270304T1530&s=": ("t=20270304T1530&s=1250.00&fn=9282000100001234&i=12345&fp=1234567890&n=1", "a receipt, Russia"),
    "_R1-AT": ("_R1-AT1_BOX1_7_2027-03-04T15:30:00_12,50_0,00_0,00_0,00_0,00_abc_def_ghi_jkl", "a receipt, Austria"),
    "V0;": ("V0;955002-00;Kassenbeleg-V1;Beleg^12.50_0.00_0.00_0.00_0.00^12.50:Bar;18;112;2027-03-04T15:30:00.000Z;2027-03-04T15:31:00.000Z;ecdsa;unixTime;abc;def", "a receipt, Germany"),
    "A:": ("A:123456789*B:999999990*C:PT*D:FT*E:N*F:20270304*G:FT 1/1*H:0*N:2.30*O:12.30*Q:abcd*R:9999", "an invoice, Portugal"),
    "01,": ("01,10,033001900111,12345678,100.00,20270304,12345678901234567890,ABCD,", "an invoice, China"), "AQ": ("AQRTaG9wAg8zMTAxMjIzOTM1MDAwMDMDFDIwMjctMDMtMDRUMTU6MzA6MDBaBAUxMS41MAUEMS41MA==", "an e-invoice, Saudi Arabia"),
}
SAMPLES |= {k: (f"https://www.{k}/fe/qr/?p=eyJmZWNoYSI6IjIwMjctMDMtMDQiLCJpbXBvcnRlIjoxMjUwfQ==", "an invoice, Argentina") for k in ("afip.gob.ar", "arca.gob.ar")}


def test_beginnings_of_codes():
    m = program("qr-code-explainer", "qr_explain")
    text, codes = book("qr-code-content", "beginnings"), book("qr-code-content", "payment-codes")
    named = {x for table in all_rows(text) for r in table for x in re.findall(r"`([^`]+)`", r[0])}
    named = {re.sub(r"https://www\.(\w+\.gob\.ar)/fe/qr/", r"\1", x) for x in named} - {"*B:", ",", "AR", "AS", "AT"}
    named |= {"RTP", "|PL|"}
    assert named == set(SAMPLES), named ^ set(SAMPLES)
    for beginning, (code, kind) in SAMPLES.items():
        assert code.startswith(beginning) or beginning in code[:24], beginning
        r = m.explain(code)
        assert r.kind.startswith(kind), (beginning, r.kind)
    for beginning in ("otpauth://", "upi://mandate", "javascript:", "tg://login"):
        assert m.explain(SAMPLES[beginning][0]).warn, beginning
    assert m.explain("tel:*21*123#").warn and "warn" in next(line for line in text.splitlines() if "`tel:`" in line)
    line = next(x for x in codes.splitlines() if "Example:" in x)
    code = re.search("`(.*)`", line)[1]
    assert m.pieces(code) == [("58", "BR"), ("59", "ANA SILVA"), ("60", "SAO PAULO")]
    parts, systems, money, single = all_rows(codes)
    known = {k.strip().lower() for r in systems for k in r[0].split(",")}
    assert known <= set(m.NETWORKS) and all(any(m.NETWORKS[k.strip().lower()].split(",")[0].split()[0] in r[1] for k in r[0].split(",")) for r in systems)
    currencies = {r[i]: r[i + 1] for r in money for i in range(0, len(r), 2)}
    assert len(currencies) == 44 and all(m.CURRENCY[k] == v for k, v in currencies.items())


def test_rules_for_links():
    m, page = program("qr-code-explainer", "qr_explain"), PAGES["qr-code-content"]
    look = lambda address: m.explain(address)
    owner = lambda address: dict(look(address).fields).get("belongs to")
    assert "`mybank.com.pay-secure.example` belongs to `pay-secure.example`" in page and owner("https://mybank.com.pay-secure.example/x") == "pay-secure.example"
    for ending in re.findall(r"`(\.\w+\.\w+)`", page.split("With endings such as")[1].split("\n\n")[0]):
        assert owner(f"https://www.shop{ending}/x") == f"shop{ending}"
    example = re.search(r"`(https://www\.mybank[^`]+)`", page)[1]
    assert owner(example) == "pay-now.example" and look(example).warn
    assert "`https://203.0.113.7/pay`" in page and look("https://203.0.113.7/pay").warn
    for ending in (".apk", ".exe", ".msi", ".dmg", ".mobileconfig"):
        assert f"`{ending}`" in page and look(f"https://shop.example/get/app{ending}").warn
    for host in ("bit.ly/x", "t.co/x", "someone.github.io/", "someone.netlify.app/", "sites.google.com/view/x", "forms.gle/x"):
        r = look(f"https://{host}")
        assert f"`{host.replace('someone.', '').split('/')[0]}`" in page and r.note and not r.warn, host


def test_lines_of_bank_codes():
    m, text = program("qr-code-explainer", "qr_explain"), book("qr-code-content", "payment-codes")
    lines = [f"line {i}" for i in range(1, 32)]
    lines[0], lines[3], lines[18], lines[19], lines[27], lines[28], lines[30] = "SPC", "CH4431999123000889012", "12.50", "CHF", "QRR", "210000000003139471430009017", "EPD"
    r = dict(m.explain("\n".join(lines)).fields)
    swiss = text.split("**SPC")[1].split("\n\n")[0].replace("\n", " ")
    assert "Line 4 IBAN" in swiss and r["IBAN"] == lines[3] and "19 amount, 20 CHF or EUR" in swiss and r["amount"] == "CHF 12.50"
    assert "5 to 11 the receiver" in swiss and r["to"] == "line 6" and "line 11" in r["address"] and "21 to 27 the payer" in swiss and r["from"] == "line 22"
    assert "29 reference, 30 message, 31 EPD" in swiss and r["reference"] == lines[28] and r["message"] == "line 30"
    euro = text.split("**BCD")[1].split("\n\n")[0].replace("\n", " ")
    lines = ["BCD", "002", "1", "SCT", "line 5", "line 6", "DE89370400440532013000", "EUR12.50", "line 9", "line 10", "line 11", "line 12"]
    r = dict(m.explain("\n".join(lines)).fields)
    assert "5 BIC, 6 name of the receiver, 7 IBAN, 8 amount" in euro and (r["BIC"], r["to"], r["IBAN"], r["amount"]) == ("line 5", "line 6", lines[6], "EUR 12.50")
    assert "10 reference, 11 message, 12 a note" in euro and (r["reference"], r["message"], r["info"]) == ("line 10", "line 11", "line 12")
    slovenia = dict(m.explain("\n".join(["UPNQR", *(f"line {i}" for i in range(2, 9)), "00000001250", *(f"line {i}" for i in range(10, 20))])).fields)
    assert "9 amount in cents, 13 purpose, 14 due date, 15 IBAN of the receiver, 16 reference, 17 to 19 receiver" in text
    assert (slovenia["amount"], slovenia["message"], slovenia["due"], slovenia["IBAN"], slovenia["reference"], slovenia["to"]) == ("EUR 12.50", "line 13", "line 14", "line 15", "line 16", "line 17, line 18, line 19")
    hungary = dict(m.explain("\n".join(["HCT", *(f"line {i}" for i in range(2, 7)), "HUF1000", *(f"line {i}" for i in range(8, 11))])).fields)
    assert "5 name, 6 IBAN, 7 amount such as HUF1000, 8 valid until, 10 message" in text
    assert (hungary["to"], hungary["IBAN"], hungary["amount"], hungary["valid until"], hungary["message"]) == ("line 5", "line 6", "HUF 1000", "line 8", "line 10")
