"""Five skills for every country: invoices, spending, working hours, letters for many people, and two lists that belong together."""
import csv
import random
import re
import zipfile
from datetime import date, datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest
from test_docs import docx
from test_everyday import load

INVOICE, HOURS, MATCH, MERGE, SPEND = ("invoice-maker/make_invoice.py", "timesheet-calculator/hours.py", "list-matcher/match_lists.py", "mail-merge/merge.py", "spending-summary/spending.py")
read = lambda path: list(csv.reader(path.read_text(encoding="utf-8-sig").splitlines()))


def test_invoices_add_up(run):
    """Whatever the invoice maker writes, the invoice check finds nothing wrong."""
    rng = random.Random(4)
    for _ in range(25):
        rows = "description,qty,unit_price,discount,tax\n" + "".join(f"Item {i},{Decimal(rng.randrange(1, 2000)) / rng.choice((1, 2, 4))},{Decimal(rng.randrange(1, 100000)) / 100},{rng.choice(['', '5%', '12.5%', '1.00'])},{rng.choice(['', '7', '9+9'])}\n" for i in range(rng.randrange(1, 6)))
        tax, more = rng.choice(["19", "8.25", "0", "5+9.975"]), ["--tax-included"] * (rng.random() < 0.3)
        out = run(INVOICE, "i.csv", "--number", 1, "--seller", "x", "--buyer", "y", "--currency", "EUR", "--tax", tax, *more, ok=0, files={"i.csv": rows})[1]
        taxes, total = (x.replace(",", "") for x in re.search(r"tax ([\d,.]+), total ([\d,.]+) EUR", out).groups())
        assert "The printed numbers are right." in run("invoice-math-check/invoice_check.py", "i.csv", "--tax", tax, *more, "--tax-amount", taxes, "--total", total, ok=0)[1], rows


def test_an_invoice_page(run):
    rows = "description,qty,unit,unit_price,discount,tax\nLogo <b>,1,,450.00,,\nWebsite,12.5,h,60,10%,\nCards,500,,0.085,,7\n"
    run(INVOICE, "i.csv", "--seller", "me.txt", "--buyer", "Acme GmbH; Ring 7", "--number", "2027-001", "--date", "2027-01-05", "--due", 14, "--tax", 19, "--currency", "EUR", "--lang", "de", "--paid", 100, ok=0, files={"i.csv": rows, "me.txt": "Ana & Co\nLisboa\n"})
    page = (run.dir / "invoice.html").read_text(encoding="utf-8")
    text = re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", page.split("<body>")[1]))
    for x in ("Rechnung", "2027-001", "Fällig am 2027-01-19", "Ana &amp; Co", "Acme GmbH", "Logo &lt;b&gt;", "12,5 h", "60,00", "0,085", "675,00", "1.167,50", "MwSt. 7% (42,50) 2,98", "MwSt. 19% (1.125,00) 213,75", "Gesamtbetrag 1.384,23 EUR", "-100,00", "Zu zahlen 1.284,23 EUR"):
        assert x in text, (x, text)
    assert "@" not in re.sub("@(page|media)", "", page)


def test_many_invoices_from_one_table(run):
    rows = "number,buyer,description,qty,unit_price\n7,Ana; Lisboa,Lesson,4,100000\n,,Book,1,20000\n8,Ben; Porto,Lesson,2,100000\n"
    out = run(INVOICE, "i.csv", "--seller", "me", "--currency", "INR", "--tax", "9+9", "--tax-name", "CGST+SGST", "--lang", "en-IN", ok=0, files={"i.csv": rows})[1]
    page = (run.dir / "invoice.html").read_text(encoding="utf-8")
    assert "7: 2 lines, net 4,20,000.00, tax 75,600.00, total 4,95,600.00 INR" in out and page.count("<article>") == 2 and page.count("CGST 9%") == 2 and page.count("SGST 9%") == 2
    assert run(INVOICE, "i.csv", "--currency", "KWD", "--lang", "ar", ok=0)[1].count("is missing") == 2 and 'dir="rtl"' in (run.dir / "invoice.html").read_text(encoding="utf-8")
    assert "needs --words with 20 texts" in run(INVOICE, "i.csv", "--currency", "EUR", "--lang", "cy", ok=1)[1]


def test_words_of_invoices():
    m = load("invoice-maker/scripts/make_invoice.py")
    assert len(m.WORDS) == 35 and all(len(w) == 20 and all(w.values()) for w in m.WORDS.values())
    babel = pytest.importorskip("babel.numbers")
    for lang in (*m.WORDS, "de-CH", "es-MX", "fr-CA", "en-ZA", "pt-PT", "de-AT", "hr", "sk", "bg"):
        signs = m.SIGNS.get(lang) or m.SIGNS.get(lang.split("-")[0]) or (".", ",")
        for v in ("12345.67", "999", "-0.05"):
            want = babel.format_decimal(Decimal(v), format="#,##0.00", locale=lang.replace("-", "_"), numbering_system="latn")
            assert m.money(Decimal(v), 2, signs) == re.sub("[\u200e\u200f\u061c]", "", want).replace("\u2212", "-").replace("'", "’"), lang


def test_spending_loses_nothing(run):
    rng, rows, day = random.Random(2), [], date(2026, 8, 20)
    for i in range(130):
        rows.append((day + timedelta(i), rng.choice(["LIDL SAGT DANKE 1234", "Café Müller", "Shell 5521", "NETFLIX.COM", "Umbuchung Sparkonto", "Rinaldi Schuhe"]), Decimal(rng.randrange(100, 9000)) / 100))
    text = "Buchungstag;Verwendungszweck;Betrag\n" + "".join(f"{d:%d.%m.%Y};{t};{-v}".replace(".", ",").replace(f"{d:%d,%m,%Y}", f"{d:%d.%m.%Y}") + "\n" for d, t, v in rows) + "01.10.2026;Gehalt;2500,00\n"
    rules = "lidl, aldi = Essen\ncafe = Restaurant\nshell = Auto  # Tanken\nnetflix = Abos\nsparkonto = -\n"
    _, out = run(SPEND, "s.csv", "--rules", "r.txt", "--budget", "essen=100, Auto=5000", "--out", "o.csv", "--items", "i.csv", ok=0, files={"s.csv": text.encode("cp1252"), "r.txt": rules})
    want = lambda *names: sum(v for _, t, v in rows if any(n in t for n in names))
    table = {r[0]: r for r in read(run.dir / "o.csv")}
    assert Decimal(table["Essen"][6]) == want("LIDL") and Decimal(table["Restaurant"][6]) == want("Café") and Decimal(table["(not sorted yet)"][6]) == want("Rinaldi") and Decimal(table["total"][6]) == want("") - want("Spar")
    assert f"left out {sum('Spar' in t for _, t, _ in rows)} charges of {want('Spar'):,.2f}" in out and "2,500.00 came in" in out and "budget Essen 100.00: above it in" in out and "budget Auto 5,000.00: kept" in out and "rinaldi schuhe" in out
    items = read(run.dir / "i.csv")
    assert len(items) == 131 and sum(Decimal(r[2]) for r in items[1:]) == want("")
    assert "write it as" in run(SPEND, "s.csv", "--rules", "b.txt", ok=1, files={"b.txt": "just words\n"})[1]


def test_hours_to_the_minute(run):
    rows = "Datum;Beginn;Ende;Pause;Projekt\nMo 04.01.2027;08:30;17:15;45;A\n05.01.2027;8.00;18.30;0:30;B\n06.01.2027;22:00;06:15;;A\n08.01.2027;6 PM;11:30 PM;;B\n09.01.2027;09:00;13:00;;A\n10.01.2027;09:00;;;A\n27.03.2027;22:00;06:00;;A\n28.03.2027;14:00;18:00;;A\n"
    _, out = run(HOURS, "t.csv", "--columns", "date=Datum,start=Beginn,end=Ende,break=Pause", "--pay", "15.50", "--overtime-day", 8, "--overtime-week", 30, "--night-extra", 25, "--weekend-extra", 50, "--auto-break", "6=30",
                 "--target-week", 32, "--tz", "Europe/Berlin", "--rest", 11, "--by", "Projekt", "--out", "h.csv", ok=0, files={"t.csv": rows})
    assert "all: 45:45 (45.75) hours in 7 shifts, overtime 5:15 (5.25), balance -18:15, at night (22-6) 15:45 (15.75), on weekends and holidays 14:30 (14.50)" in out
    assert "pay: hours 709.13 + overtime 40.69 + night 61.03 + weekend and holidays 112.38 = 923.22" in out and "A 30:15 (30.25); B 15:30 (15.50)" in out
    for x in ("line 7: left out, the end is missing", "line 8: the clocks change during this shift; the real 7:00 hours", "line 6: only 9.5 hours of rest"):
        assert x in out, x
    assert [r[4] for r in read(run.dir / "h.csv")[1:]] == ["8.00", "10.00", "7.75", "5.50", "4.00", "6.50", "4.00"]


def test_hours_of_random_shifts(run):
    rng, zone, rows, want, dark = random.Random(8), ZoneInfo("America/New_York"), ["name,start,end,break"], {}, {}
    for i in range(150):
        start = datetime(2027, 1, 1) + timedelta(days=rng.randrange(360), minutes=rng.randrange(1440))
        end, off = start + timedelta(minutes=rng.randrange(60, 700)), rng.randrange(0, 50)
        real = int((end.replace(tzinfo=zone).astimezone(ZoneInfo("UTC")) - start.replace(tzinfo=zone).astimezone(ZoneInfo("UTC"))).total_seconds() // 60)
        who = rng.choice(["Ana", "李", "Omar"])
        if real <= off + 60:
            continue
        rows.append(f"{who},{start:%Y-%m-%d %H:%M},{end:%I:%M %p},{off}")
        want[who] = want.get(who, 0) + real - off
        dark[who] = dark.get(who, 0) + min(real - off, sum((start + timedelta(minutes=k)).hour in (22, 23, 0, 1, 2, 3, 4, 5) for k in range(int((end - start).total_seconds() // 60))))
    out = run(HOURS, "t.csv", "--tz", "America/New_York", ok=0, files={"t.csv": "\n".join(rows)})[1]
    got = {name: (int(h) * 60 + int(m), int(nh) * 60 + int(nm)) for name, h, m, nh, nm in re.findall(r"\n(\w+): week from.*?\nall: (\d+):(\d\d) .*?at night \(22-6\) (\d+):(\d\d)", out, re.S)}
    assert got == {k: (want[k], dark[k]) for k in want}


def test_letters_for_everybody(run):
    people = "Name;Street;Extra;City;Date;Amount\nAna & Ben <Silva>;Ring 5;;Dresden;05.01.2027;1.250,50\n王小明;Hauptstr. 7;c/o Müller;Berlin;15.02.2027;99,995\nAna & Ben <Silva>;Ring 5;;Dresden;05.01.2027;7\n"
    files = {"t.docx": docx("{Name}", "{extra}", "{Street}, {{city}}", "Pay «Amount|$1,234.50» by {date|12/31/2026}."), "p.csv": people}
    out = run(MERGE, "t.docx", "p.csv", "-o", "l", "--file", "To {name}/x", ok=0, files=files)[1]
    assert sorted(f.name for f in (run.dir / "l").iterdir()) == ["To Ana & Ben Silva x (2).docx", "To Ana & Ben Silva x.docx", "To 王小明 x.docx"] and "extra is empty on lines 2, 4" in out.lower()
    from conftest import load as load_file
    f = load_file("shared/files.py")
    assert f.read(str(run.dir / "l/To Ana & Ben Silva x.docx")) == "Ana & Ben <Silva>\nRing 5, Dresden\nPay $1,250.50 by 01/05/2027.\n"
    assert f.read(str(run.dir / "l/To 王小明 x.docx")) == "王小明\nc/o Müller\nHauptstr. 7, Berlin\nPay $100.00 by 02/15/2027.\n"
    run(MERGE, "t.docx", "p.csv", "-o", "all.docx", ok=0)
    with zipfile.ZipFile(run.dir / "all.docx") as z:
        xml = z.read("word/document.xml").decode()
    assert xml.count("<w:pageBreakBefore/>") == 2 and f.read(str(run.dir / "all.docx")).count("Pay $") == 3
    run(MERGE, "m.txt", "p.csv", "-o", "m.csv", ok=0, files={"m.txt": "Dear {name},\n{extra}\n{keep this} {amount|1.234,5}\n"})
    f_rows = f.table(str(run.dir / "m.csv"))
    assert f_rows[0][1]["text"] == "Dear Ana & Ben <Silva>,\n{keep this} 1.250,5" and f_rows[1][1]["text"].splitlines()[1] == "c/o Müller"
    assert "has no column nmae" in run(MERGE, "u.docx", "p.csv", "--check", ok=1, files={"u.docx": docx("{nmae} {city}")})[1]
    assert "line 2 of the table: cannot read the number 'Dresden'" in run(MERGE, "u.docx", "p.csv", ok=1, files={"u.docx": docx("{city|1.5}")})[1]


def test_letters_split_by_word(run):
    """Word often cuts {name} into several pieces, and the form of the first piece counts."""
    w = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    r = lambda t, form: f"<w:r><w:rPr><w:{form}/></w:rPr><w:t>{t}</w:t></w:r>"
    with zipfile.ZipFile(run.dir / "t.docx", "w") as z:
        z.writestr("word/document.xml", f'<w:document {w}><w:body><w:p>{r("Dear ", "i")}{r("{na", "b")}{r("me}", "b")}{r("!", "i")}</w:p><w:tbl><w:tr><w:tc><w:p>{r("{extra}", "b")}</w:p></w:tc></w:tr></w:tbl><w:sectPr><w:pgSz/></w:sectPr></w:body></w:document>')
        z.writestr("word/footer1.xml", f"<w:ftr {w}><w:p>{r('For {name}', 'i')}</w:p></w:ftr>")
    run(MERGE, "t.docx", "p.csv", "-o", "l", "--file", "{name}", ok=0, files={"p.csv": "name,extra\nAna,\nBen,x\n"})
    with zipfile.ZipFile(run.dir / "l/Ana.docx") as z:
        body, foot = z.read("word/document.xml").decode(), z.read("word/footer1.xml").decode()
    assert re.findall(r"<w:(b|i)/></w:rPr><w:t[^>]*>([^<]*)<", body) == [("i", "Dear "), ("b", "Ana"), ("b", ""), ("i", "!"), ("b", "")] and "For Ana" in foot and "<w:tc><w:p>" in body
    assert "one file can have only one header" in run(MERGE, "t.docx", "p.csv", "-o", "all.docx", ok=1)[1]


def test_two_lists(run):
    files = {"m.csv": "Name;Fee\nAna Silva;50\nMüller, Jürgen;50\nالحسن أحمد;50\nJohn Smith;50\nPeter Kowalski;50\nKarl Otto;50\n",
             "s.csv": "Day;Text;Amount\n1.1.27;SEPA SILVA ANA 2027;50\n2.1.27;Jurgen Mueller Beitrag;30\n3.1.27;احمد الحسن;50\n3.1.27;J. Smith fee;50\n4.1.27;Strom AG;99\n5.1.27;Peter Kowalsky 2027;20\n6.1.27;Peter Kowalski Rest;30\n7.1.27;Ana Silva extra;10\n"}
    _, out = run(MATCH, "m.csv", "s.csv", "--on", "name=text", "--inside", "--sum", "amount", "--owed", "fee", "--out", "r.csv", ok=1, files=files)
    rows = {r[0]: r for r in read(run.dir / "r.csv")}
    assert [rows[n][2] for n in ("Ana Silva", "Müller, Jürgen", "الحسن أحمد", "John Smith", "Peter Kowalski", "Karl Otto")] == ["yes", "likely", "yes", "likely", "likely", "no"]
    assert [rows[n][6] for n in ("Ana Silva", "Müller, Jürgen", "الحسن أحمد", "John Smith", "Peter Kowalski", "Karl Otto")] == ["-10", "20", "0", "0", "0", "50"]
    assert "Amount: 240 for the first list, 99 for nobody, 339 in all" in out and "Strom AG" in out.split("only in s.csv")[1]
    _, out = run(MATCH, "a.csv", "b.csv", "--on", "phone=tel", ok=0, files={"a.csv": "phone\n+49 30 1234567\n0770 123 4567\n", "b.csv": "tel\n(030) 123-4567\n٠٠٩٦٤ ٧٧٠ ١٢٣ ٤٥٦٧\n"})
    assert "2 found" in out
    assert "error: b.csv has no column mail. It has: tel" in run(MATCH, "a.csv", "b.csv", "--on", "phone=mail", ok=1)[1]
    _, out = run(MATCH, "c.csv", "d.csv", "--on", "first+last=who", ok=1, files={"c.csv": "first,last\nAnna,Berg\nAnne,Berg\nMax,Lang 12\n", "d.csv": "who\nAnn Berg\nMax Lang 13\n"})
    assert "fit several" in out and "1 found" not in out


def test_typing_mistakes_in_a_long_list(run):
    rng, syllables = random.Random(3), "ber man stein hof bach feld schmidt sch ler ko wal ski son sen ini ez san tos chen wang kum pat el yen har".split()
    people = sorted({f"{rng.choice('Anna Ben Carla David Emma Felix Greta Hans Omar Priya Li Sofia'.split())} {''.join(rng.choice(syllables) for _ in range(3)).capitalize()}" for _ in range(400)})
    rows, truth = [], {}
    for p in people:
        i, kind = rng.randrange(1, len(p) - 1), rng.random()
        q = p if kind < 0.4 else ", ".join(reversed(p.split(" "))) if kind < 0.6 else p.upper() if kind < 0.7 else p[:i] + p[i + 1:] if kind < 0.85 else p[:i] + rng.choice("aeiou") + p[i + 1:]
        if rng.random() < 0.8 and q not in truth:
            rows.append(q)
            truth[q] = p
    run(MATCH, "a.csv", "b.csv", "--on", "name=who", "--out", "r.csv", files={"a.csv": "name\n" + "\n".join(people), "b.csv": "who\n" + "\n".join(f'"{q}"' for q in rows)})
    got = {q: r[0] for r in read(run.dir / "r.csv")[1:] for q in r[2].split("; ") if q}
    assert sum(truth[q] == p for q, p in got.items()) > 0.96 * len(rows) and sum(truth[q] != p for q, p in got.items()) <= 2
