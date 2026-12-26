import importlib.util
import random
from fractions import Fraction

from conftest import SKILLS


def load(path):
    skill, rest = path.split("/", 1)
    spec = importlib.util.spec_from_file_location(path.replace("/", "_"), SKILLS[skill] / rest)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_settle_exact_cents(run):
    _, out = run("shared-expenses-settler/settle.py", "e.csv", ok=0, files={
        "e.csv": "paid_by,amount,for,note\nAli,100,,dinner\nSara,20,Ali;Sara,taxi\nOmar,0.01,Ali:2;Omar:1,\n"})
    assert "Omar pays Ali 33.32" in out or "Omar pays Ali 33.33" in out
    assert "120.01 in total, 3 people" in out


def test_settle_finds_the_fewest_transfers(tmp_path):
    m = load("shared-expenses-settler/scripts/settle.py")
    # Two independent pairs and one triple: greedy by size alone needs more than the 4 transfers that are enough.
    bal = {"a": 700, "b": -700, "c": 500, "d": -500, "e": 900, "f": -300, "g": -600}
    transfers, exact = m.settle(bal)
    assert exact and len(transfers) == 4
    r = random.Random(1)
    for _ in range(200):
        v = [r.randint(-50, 50) for _ in range(r.randint(1, 8))]
        bal = {str(i): x for i, x in enumerate(v + [-sum(v)])}
        transfers, _ = m.settle(bal)
        left = dict(bal)
        for who, to, amount in transfers:
            assert amount > 0
            left[who] += amount
            left[to] -= amount
        assert not any(left.values())
        assert len(transfers) <= max(sum(x != 0 for x in bal.values()) - 1, 0)


def test_settle_rejects_bad_lines(run):
    assert "line 2" in run("shared-expenses-settler/settle.py", "e.csv", ok=1, files={"e.csv": "paid_by,amount\nAli,ten\n"})[1]
    assert "decimals" in run("shared-expenses-settler/settle.py", "e.csv", "--decimals", 0, ok=1, files={"e.csv": "paid_by,amount\nAli,10.5\n"})[1]


def test_recurring(run):
    lines = ["Datum;Verwendungszweck;Betrag"]
    for m in range(1, 13):
        lines.append(f"{5:02}.{m:02}.2026;NETFLIX.COM 86{m:02}21;-{'12,99' if m < 7 else '13,99'}")
        lines.append(f"{(m * 7) % 27 + 1:02}.{m:02}.2026;REWE MARKT {m};-{20 + m * 9 % 37},10")
    for m in (1, 2, 3, 4):
        lines.append(f"14.{m:02}.2026;FITNESS CLUB;-1.029,50")
    lines.append("03.03.2026;Gehalt;2.500,00")
    _, out = run("recurring-charges-finder/recurring.py", "s.csv", ok=0, files={"s.csv": "\n".join(lines)})
    assert "netflix com | monthly | 13.99 | 167.88 | 12 | 2026-12-05 | rose from 12.99" in out
    assert "fitness club | monthly | 1,029.50" in out and "may have stopped" in out
    assert "gehalt" not in out and "Still running: 167.88" in out


def test_loan(run):
    _, out = run("loan-planner/loan.py", "--amount", 10000, "--rate", 8, "--months", 36, "--extra", 50, ok=0)
    assert "313.36" in out and "true yearly rate     8.00%" in out and "instead of 36" in out
    _, out = run("loan-planner/loan.py", "--amount", 10000, "--rate", 6, "--months", 36, "--flat", ok=0)
    assert "327.78" in out and "true yearly rate     11.08%" in out
    _, out = run("loan-planner/loan.py", "--amount", 1200, "--rate", 0, "--months", 12, ok=0)
    assert "100.00" in out and "interest             0.00" in out


def test_recipe(run):
    text = "2 eggs\n1 1/2 cups flour\n½ tsp salt\n200 g butter\n2-3 cloves garlic\nنصف كوب سكر\n٣ بيضات\na pinch of love\n1.5 kg meat\n"
    _, out = run("recipe-scaler/scale.py", "r.txt", "--servings", 4, 8, ok=0, files={"r.txt": text})
    for line in ("4 eggs", "3 cups flour", "1 tsp salt", "400 g butter", "4-6 cloves garlic", "1 كوب سكر", "6 بيضات", "a pinch of love", "3 kg meat"):
        assert line in out.splitlines(), (line, out)
    assert "start lower" in out and "tsp salt" in out.split("start lower")[1]
    _, out = run("recipe-scaler/scale.py", "r.txt", "--pan", 20, 26, ok=0)
    assert "times 1.69" in out and "340 g butter" in out
    m = load("recipe-scaler/scripts/scale.py")
    assert m.nice(Fraction(1, 100), "tsp")[0] == "⅛"


def test_calendar(run):
    csv = ("title,start,end,duration,location,notes,repeat,until,remind\n"
           "\"اجتماع, مهم؛ مع الفريق كله حول خطة السنة القادمة وما بعدها من خطوات\",2027-03-24 09:00,,45,Berlin,\"a;b\nc\",weekly:WE,2027-04-14,30\n"
           "Holiday,2027-05-01,,,,,,,\nPay day,2027-01-31 08:00,,,,,monthly,,\n")
    _, out = run("calendar-file-maker/make_ics.py", "e.csv", "--tz", "Europe/Berlin", "-o", "e.ics", ok=0, files={"e.csv": csv})
    assert "Wed 2027-03-24 09:00-09:45" in out and "Sat 2027-05-01  Holiday" in out and "no day 31" in out
    raw = (run.dir / "e.ics").read_bytes()
    assert all(len(x) <= 75 for x in raw.split(b"\r\n")) and b"\n" not in raw.replace(b"\r\n", b"")
    text = raw.replace(b"\r\n ", b"").decode()
    assert "RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU" in text and "UNTIL=20270414T215959Z" in text
    assert "DTEND;VALUE=DATE:20270502" in text and "TRIGGER:-PT30M" in text and "a\\;b\\nc" in text
    assert "05/01/2027 can be read in two ways" in run("calendar-file-maker/make_ics.py", "b.csv", "--tz", "Asia/Baghdad", ok=1, files={"b.csv": "title,start\nX,05/01/2027\n"})[1]
    assert "unknown time zone" in run("calendar-file-maker/make_ics.py", "e.csv", "--tz", "Baghdad", ok=1)[1]


def test_duplicates(run):
    big = b"x" * 70000
    files = {"p/a.jpg": big + b"1", "p/copy/b.jpg": big + b"1", "p/c.jpg": big + b"2", "p/d.txt": "hi", "p/e.txt": "hi", "p/f.txt": "ho", "p/empty1": "", "p/empty2": ""}
    _, out = run("duplicate-file-finder/find_duplicates.py", "p", "--csv", "d.csv", ok=0, files=files)
    assert "8 files" not in out and "2 groups" in out and "68.4 KB" in out
    assert (run.dir / "d.csv").read_text(encoding="utf-8-sig").count("copy") >= 2
    assert all((run.dir / f).exists() for f in files)


def test_redact_and_restore(run):
    text = ("Dear Ali Hassan, write to ali.h@example.com or ALI.H@example.com, call +964 770 123 4567 or ٠٧٧٠١٢٣٤٥٦٧.\n"
            "IBAN DE89 3704 0044 0532 0130 00 AND card 4111 1111 1111 1111, server 192.168.1.10, v1.2.3, date 2026-12-26 and 26/12/2026.\n"
            "Order 123456789, price 1,250.00, desk 654321, key ghp_" + "a1B2" * 9 + "\n")
    _, out = run("private-data-redactor/redact.py", "l.txt", "-o", "s.txt", "--name", "ali hassan", "--map", "m.json", ok=0, files={"l.txt": text})
    safe = (run.dir / "s.txt").read_text(encoding="utf-8")
    assert safe == ("Dear [NAME_1], write to [EMAIL_1] or [EMAIL_1], call [PHONE_1] or [PHONE_2].\n"
                    "IBAN [IBAN_1] AND card [CARD_1], server [IP_1], v1.2.3, date 2026-12-26 and 26/12/2026.\n"
                    "Order [NUMBER_1], price 1,250.00, desk 654321, key [KEY_1]\n")
    assert "1 numbers with six or more digits" in out and "Hassan" not in out and "4111" not in out
    run("private-data-redactor/redact.py", "s.txt", "-o", "r.txt", "--restore", "m.json", ok=0)
    assert (run.dir / "r.txt").read_text(encoding="utf-8") == text.replace("ALI.H", "ali.h")


def test_photo_without_metadata_is_unchanged(run):
    import base64
    tiny = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")
    assert "nothing hidden" in run("photo-privacy-cleaner/clean_photo.py", "a.png", ok=0, files={"a.png": tiny})[1]
    assert (run.dir / "clean/a.png").read_bytes() == tiny
    assert "not a JPEG" in run("photo-privacy-cleaner/clean_photo.py", "a.txt", ok=1, files={"a.txt": "hello there"})[1]


def test_calendar_with_flights_holidays_and_lessons(run):
    rows = ("title,start,end,duration,repeat,times,skip,remind,tz,end_tz,until\n"
            'Yoga,2027-01-05 18:30,,1:30,"weekly:TU,TH",10,2027-01-19; 2027-02-02,2h,,,\n'
            "Flight,17/01/2027 6:30 PM,17/01/2027 10:05 PM,,,,,1d,Asia/Baghdad,Asia/Dubai,\n"
            "Night,20/01/2027 22:00,06:00,,,,,,,,\nBoard,12/01/2027 09:00,,,monthly:2TU,,,,,,31/12/2027\nPay,31/01/2027,,,monthly:last,6,,,,,\n")
    _, out = run("calendar-file-maker/make_ics.py", "e.csv", "--tz", "Asia/Baghdad", ok=0, files={"e.csv": rows})
    assert "10 times, last on Thu 2027-02-11" in out and "last on Tue 2027-12-14" in out and "last on Wed 2027-06-30" in out and "[Asia/Baghdad to Asia/Dubai]" in out and "22:00-06:00 (+1 day)" in out
    text = (run.dir / "events.ics").read_bytes().replace(b"\r\n ", b"").decode()
    assert "COUNT=12" in text and text.count("EXDATE") == 2 and "DTEND;TZID=Asia/Dubai:20270117T220500" in text and "BYDAY=2TU" in text and "BYMONTHDAY=-1" in text and "TRIGGER:-PT1440M" in text and text.count("BEGIN:VTIMEZONE") == 2
    for bad, why in (("X,2027-01-06 10:00,,,weekly:TU,,,,,,", "does not follow the rule"), ("X,2027-01-06 10:00,,,,3,,,,,", "need something in the column repeat"), ("X,2027-13-06,,,,,,,,,", "cannot read the date"),
                     ("X,2027-01-06 27:00,,,,,,,,,", "cannot read"), ("X,2027-01-06 10:00,2027-01-05 10:00,,,,,,,,", "the end is not after the start")):
        assert why in run("calendar-file-maker/make_ics.py", "b.csv", "--tz", "Asia/Baghdad", ok=1, files={"b.csv": rows.split("\n")[0] + "\n" + bad + "\n"})[1], bad


def test_copies_are_moved_and_come_back(run):
    s = "duplicate-file-finder/find_duplicates.py"
    files = {"p/a/x.txt": "same", "p/Photos/x.txt": "same", "p/a/x (1).txt": "same", "p/node_modules/x.txt": "same", "p/a/other.txt": "else"}
    _, out = run(s, "p", "--prefer", "p/Photos", "--move-to", "copies", ok=0, files=files)
    there = lambda: sorted(f.relative_to(run.dir).as_posix() for f in run.dir.rglob("*.txt"))
    assert "keep" in out and there() == ["copies/p/a/x (1).txt", "copies/p/a/x.txt", "p/Photos/x.txt", "p/a/other.txt", "p/node_modules/x.txt"]
    assert "2 files are back" in run(s, "--undo", "copies/moved.csv", ok=0)[1] and there() == sorted(files)
    assert "does not lie inside" in run(s, "p", "--move-to", "p/z", ok=1)[1] and there() == sorted(files)


def test_redact_word_files_and_columns(run):
    import re
    import zipfile
    w = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    r = lambda t, form="b": f"<w:r><w:rPr><w:{form}/></w:rPr><w:t>{t}</w:t></w:r>"
    parts = {"word/document.xml": f'<w:document {w}><w:body><w:p>{r("Ana Si")}{r("lva", "i")}{r(" and ana@exa")}{r("mple.com", "i")}</w:p><w:p><w:del w:author="Ana Silva"><w:r><w:delText>ACME GmbH</w:delText></w:r></w:del></w:p></w:body></w:document>',
             "word/header1.xml": f"<w:hdr {w}><w:p>{r('Acme GmbH, born 04.05.1990')}</w:p></w:hdr>", "word/comments.xml": f'<w:comments {w}><w:comment w:author="Ana Silva" w:initials="AS"><w:p>{r("Ask Ana Silva")}</w:p></w:comment></w:comments>',
             "word/_rels/document.xml.rels": '<Relationships><Relationship Id="r1" Target="mailto:ana@example.com"/></Relationships>', "docProps/thumbnail.jpeg": "x",
             "docProps/core.xml": "<x xmlns:dc='d' xmlns:cp='c'><dc:creator>Ana Silva</dc:creator><cp:lastModifiedBy>Karl</cp:lastModifiedBy><dc:title>For Ana Silva</dc:title></x>", "word/media/logo.png": "x"}
    with zipfile.ZipFile(run.dir / "c.docx", "w") as z:
        for name, text in parts.items():
            z.writestr(name, text)
    s = "private-data-redactor/redact.py"
    _, out = run(s, "c.docx", "-o", "s.docx", "--name", "Ana Silva", "--name", "Acme GmbH", "--dates", "--map", "m.json", ok=0)
    with zipfile.ZipFile(run.dir / "s.docx") as z:
        everything = {n: z.read(n).decode() for n in z.namelist()}
    left = [(n, x) for n, t in everything.items() for x in ("Ana", "Silva", "ana@", "ACME", "Acme", "1990", "Karl") if x in t]
    assert not left and "docProps/thumbnail.jpeg" not in everything and "1 pictures or attached files" in out
    assert re.findall(r"<w:t[^>]*>([^<]*)<", everything["word/document.xml"]) == ["[NAME_1]", "", " and [EMAIL_1]", ""]
    run(s, "s.docx", "-o", "b.docx", "--restore", "m.json", ok=0)
    with zipfile.ZipFile(run.dir / "b.docx") as z:
        assert "Ana Silva</w:t>" in z.read("word/document.xml").decode()
    _, out = run(s, "k.csv", "-o", "k2.csv", "--column", "Kunde", ok=0, files={"k.csv": "Liste\nKunde;Tel;Summe\nAna;030 1234567;5\nBen;;7\nAna;;1\n"})
    assert (run.dir / "k2.csv").read_text(encoding="utf-8-sig").splitlines()[1:] == ["Kunde,Tel,Summe", "[KUNDE_1],[PHONE_1],5", "[KUNDE_2],,7", "[KUNDE_1],,1"]


def test_shared_costs_in_several_currencies(run):
    s = "shared-expenses-settler/settle.py"
    costs = "paid_by,amount,currency,for\nDina,100,EUR,\nemil,5000,TRY,\nDina,50,EUR,Dina;Emil\n"
    _, out = run(s, "e.csv", "--rate", "TRY=0.02", "--people", "Dina;Emil;Finn", "--out", "r.xlsx", ok=0, files={"e.csv": costs})
    assert "250.00 in total, 3 people" in out and (run.dir / "r.xlsx").exists()
    assert "TRY" in run(s, "e.csv", ok=1)[1]


def test_recipe_in_metric_units(run):
    american = "2 1/2 cups all-purpose flour\n1 stick unsalted butter\n8 oz cream cheese\n1/2 tsp salt\n1 (14 oz) can milk\n2 eggs\nPreheat to 350°F, use a 9-inch pan.\n"
    out = run("recipe-scaler/scale.py", "r.txt", "--metric", ok=0, files={"r.txt": american})[1]
    assert [x for x in out.splitlines() if x] == ["600 ml all-purpose flour", "115 g unsalted butter", "225 g cream cheese", "1/2 tsp salt", "1 (400 g) can milk", "2 eggs", "Preheat to 175 °C, use a 23 cm pan."]
    out = run("recipe-scaler/scale.py", "r.txt", "--metric", "--servings", 4, 6, ok=0)[1]
    assert "900 ml all-purpose flour" in out and "¾ tsp salt" in out and "1½ (400 g) can milk" in out and "3 eggs" in out


def test_loan_from_the_payment(run):
    s = "loan-planner/loan.py"
    out = run(s, "--payment", "313.36", "--rate", 8, "--months", 36, ok=0)[1]
    assert "pays for a loan of 9,999.8" in out
    out = run(s, "--payment", 300, "--rate", 8, "--amount", 10000, "--out", "p.csv", "--start", "2027-01-31", ok=0)[1]
    plan = (run.dir / "p.csv").read_text(encoding="utf-8-sig").splitlines()
    assert "in 38 months" in out and len(plan) == 39 and plan[2].startswith("2,2027-02-28,") and plan[-1].endswith(",0.00")
    assert "does not cover the interest" in run(s, "--payment", 50, "--rate", 8, "--amount", 10000, ok=1)[1] and "give two of these" in run(s, "--rate", 8, "--amount", 10000, ok=1)[1]


def test_statements_of_several_months(run):
    month = lambda m: f"Date,Description,Amount\n2026-{m:02}-17,NETFLIX COM {m}1,-15.49\n2026-{m:02}-20,SHOP {m}7,-{m}.00\n"
    files = {f"{m}.csv": month(m) for m in range(1, 6)}
    files["6.csv"] = month(6) + "2026-05-17,NETFLIX COM 51,-15.49\n"  # overlaps with May
    _, out = run("recurring-charges-finder/recurring.py", *files, "--out", "r.csv", ok=0, files=files)
    assert "netflix com | monthly | 15.49 | 185.88 | 6 |" in out and (run.dir / "r.csv").read_text(encoding="utf-8-sig").splitlines()[1].startswith("netflix com,monthly,15.49,185.88,6,2026-06-17")
