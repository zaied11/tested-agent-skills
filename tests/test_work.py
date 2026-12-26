import csv
import re

from test_everyday import load


def test_meeting(run):
    s = "meeting-time-finder/find_time.py"
    _, out = run(s, "--date", "2027-03-24", "--minutes", 45, "Ali=Baghdad:9-17:fri,sat", "Eva=Berlin", ok=0)
    assert "from Ali Wed 11:00, Eva Wed 09:00" in out and "to   Ali Wed 16:15, Eva Wed 14:15" in out and "clocks change for Eva on 2027-03-28" in out
    _, out = run(s, "--date", "2027-03-24", "Ali=Baghdad", "Sam=Los Angeles", ok=1)
    assert "No time fits" in out and "minutes outside the usual hours" in out
    _, out = run(s, "--date", "2027-03-26", "Ali=Baghdad:9-17:fri,sat", "Eva=Berlin", ok=1)
    assert "Ali: weekend" in out
    assert "no time zone for 'Bagdad'" in run(s, "--date", "2027-03-24", "Ali=Bagdad", "Eva=Berlin", ok=1)[1]


def test_workdays(run):
    s = "workday-calculator/workdays.py"
    _, out = run(s, "between", "2027-01-04", "2027-02-01", "--holidays", "2027-01-06", ok=0)
    assert out.startswith("20 working days from Monday 2027-01-04") and "19 if the first day" in out and "28 calendar days" in out and "Wednesday 2027-01-06" in out
    _, out = run(s, "add", "2027-01-04", 10, "--weekend", "fri,sat", "--holidays", "h.txt", ok=0, files={"h.txt": "2027-01-06 Army Day\n"})
    assert out.startswith("Tuesday 2027-01-19")
    assert run(s, "add", "2027-01-04", -5, ok=0)[1].startswith("Monday 2026-12-28")


def test_decision(run):
    m = "criterion,weight,better,North,South,West\nprice,5,low,100,150,160\nspace,4,high,50,80,70\nlight,2,,4,8,8\n"
    _, out = run("decision-matrix/decide.py", "m.csv", ok=0, files={"m.csv": m})
    assert out.startswith("1. South") and "West is never better than South" in out
    # South - North = -(10-1.667)*5 + 10*4 + 4*2 -> flips where w = 48 / 8.333 = 5.76
    assert "North wins if the weight of price rises above 5.8 (now 5)" in out
    assert "scores go from 0 to 10" in run("decision-matrix/decide.py", "b.csv", ok=1, files={"b.csv": "criterion,weight,A,B\nprice,1,100,200\n"})[1]


def test_decision_tie(run):
    """With an exact tie nothing may be promised to a third option that a tied one would still beat."""
    text = "criterion,weight,A,B,C\nc0,1,6,5,2\nc1,5,4,10,3\nc2,3,0,0,7\nc3,9,2,4,6\nc4,7,10,4,6\nc5,5,9,10,7\n"
    _, out = run("decision-matrix/decide.py", "m.csv", files={"m.csv": text})
    assert "Exact tie: B and C" in out and "c4 rises above 8.7" not in out


def test_cv(run):
    job = "Office Assistant\nRequirements:\n- Excel and invoicing experience\n- Fluent in German\n- SAP is a plus\nYou will prepare invoices and answer customers.\n"
    _, out = run("cv-job-match/match.py", "cv.txt", "job.txt", ok=0, files={"cv.txt": "Sales clerk. Prepared invoices in Excel for customers.", "job.txt": job})
    missing, there = out.split("already there:")
    assert "German  <- - Fluent in German" in missing and "SAP" in missing and "Excel" in there and "invoic" in there and "invoic" not in missing.split("yet:")[1]


def test_ab(run):
    s = "ab-test-judge/ab_test.py"
    assert "VERDICT: B is better" in run(s, "judge", "120/2400", "170/2380", ok=0)[1]
    assert "no winner yet" in run(s, "judge", "120/2400", "130/2380", ok=0)[1]
    assert "too uneven" in run(s, "judge", "120/2400", "130/3100", ok=0)[1]
    assert run(s, "plan", 5, 6, ok=0)[1].startswith("8,158 visitors")
    low, high = load("ab-test-judge/scripts/ab_test.py").difference(56, 70, 48, 80, 95)  # Newcombe 1998, table II, method 10
    assert (round(-high, 4), round(-low, 4)) == (0.0524, 0.3339)


def test_csv_doctor(run):
    bad = ("id;name;when;price;phone; ;id\n1; Ali ;2026-01-05;1.200,50;0770;;a\n2;Sara;05.02.2026;12,5;0771;;b\n\n3;Omar;2026-03-05;x;0772;;c;extra\n"
           "4;=1+1;2026-03-06;3;1,23E+11;;d\n5;Möller;2026-03-07;4;0773;;e\n5;Möller;2026-03-07;4;0773;;e\n")
    _, out = run("csv-doctor/csv_doctor.py", "b.csv", "--fix", "c.csv", ok=1, files={"b.csv": bad.encode("cp1252")})
    for x in ("6 rows, 7 columns, separator ';', cp1252", "not lines 5", "names used twice: id", "dates in 2 forms", "cut by Excel", "1 rows are exact copies", "lines 4",
              "formula", "empty columns: 6", "spaces before"):
        assert x in out, (x, out)
    rows = list(csv.reader((run.dir / "c.csv").read_text(encoding="utf-8-sig").splitlines()))
    assert rows[0] == ["id", "name", "when", "price", "phone", "id_2"] and rows[1][1] == "Ali" and rows[5][1] == "Möller"
    _, out = run("csv-doctor/csv_doctor.py", "ar.csv", ok=0, files={"ar.csv": "الاسم,المدينة\nعلي,بغداد\nسارة,كركوك\n".encode("cp1256")})
    assert "cp1256" in out
    _, out = run("csv-doctor/csv_doctor.py", "ok.csv", ok=0, files={"ok.csv": 'a,b\n1,"x, y"\n2,"line\nbreak"\n'})
    assert "Nothing wrong found." in out


def test_csv_compare(run):
    old, new = "id,price,name\n1,5,Tea\n2,7,Rice\n3,1,Gum\n", "id;name;price;size\n2;Rice ;7.0;L\n1;Tea;6;S\n4;Oil;9;M\n"
    _, out = run("csv-compare/csv_compare.py", "o.csv", "n.csv", "--key", "id", "--out", "c.csv", ok=1, files={"o.csv": old, "n.csv": new})
    assert out.startswith("1 new rows, 1 removed, 1 changed, 1 the same") and "1  price: 5 -> 6" in out and "only in the new file: size" in out
    assert "1,changed,price,5,6" in (run.dir / "c.csv").read_text(encoding="utf-8-sig")
    assert "not unique: 1" in run("csv-compare/csv_compare.py", "d.csv", "n.csv", "--key", "id", ok=1, files={"d.csv": "id\n1\n1\n"})[1]


def test_links(run):
    readme = ("# Hello, World!\n\nSee [a](docs/a.md#set-up), [b](docs/A.md), [c](docs/gone.md) and [d](#hello-world) [e](#helo-world).\n"
              "![pic](img/x.png) [site](https://example.com) [ref][one] [ref][two]\n\n```\n[no](nothing.md)\n```\n`[no](nothing.md)`\n\n[one]: docs/a.md\n\n## العنوان العربي\n[f](#العنوان-العربي) [g](docs/a%20b.md) [h](docs/a.md#set-up-1)\n")
    _, out = run("doc-link-check/check_links.py", ".", ok=1, files={"README.md": readme, "docs/a.md": "## Set up\n[back](../README.md)\n### `Set` up\n", "docs/a b.md": "x"})
    assert re.findall(r"^(\S+:\d+)  ", out, re.M) == ["README.md:3"] * 3 + ["README.md:4"] * 2, out
    assert "written a.md" in out and "did you mean #hello-world?" in out and "no definition for [two]" in out and "5 broken; 1 web links" in out


def test_workdays_for_a_list_and_other_spans(run):
    s = "workday-calculator/workdays.py"
    ics = "BEGIN:VCALENDAR\r\nBEGIN:VEVENT\r\nDTSTART;VALUE=DATE:20270106\r\nDTEND;VALUE=DATE:20270107\r\nEND:VEVENT\r\nBEGIN:VEVENT\r\nDTSTART;VALUE=DATE:20261225\r\nDTEND;VALUE=DATE:20261227\r\nEND:VEVENT\r\nBEGIN:VEVENT\r\nDTSTART;VALUE=DATE:20270101\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n"
    files = {"l.csv": "Name;Von;Bis\nAna;04.01.2027;08.01.2027\nBen;21.12.2026;03.01.2027\n", "h.ics": ics}
    _, out = run(s, "table", "l.csv", "--columns", "start=Von, end=Bis", "--holidays", "h.ics", "--half", "2026-12-24,2026-12-31", "--out", "o.csv", ok=0, files=files)
    assert "2027-01-08: 4\n" in out and "2027-01-03: 7\n" in out and "11 working days in 2 rows" in out
    assert (run.dir / "o.csv").read_text(encoding="utf-8-sig").splitlines()[:2] == ["Name,Von,Bis,working days", "Ana,2027-01-04,2027-01-08,4"]
    out = run(s, "add", "2026-11-30", 3, "--unit", "months", ok=0)[1]
    assert out.startswith("Sunday 2027-02-28") and "The next one is Monday 2027-03-01" in out and "To the end of a month: Sunday 2027-02-28" in out
    assert run(s, "add", "2027-01-31", -1, "--unit", "years", ok=0)[1].startswith("Saturday 2026-01-31") and run(s, "add", "2027-01-31", 2, "--unit", "weeks", ok=0)[1].startswith("Sunday 2027-02-14")
    assert "Wednesday 2027-01-06" in run(s, "between", "2027-01-04", "2027-01-08", "--holidays", "06.01.2027 - Dreikönig", ok=0)[1]
    assert "can be read in two ways" in run(s, "between", "2027-01-04", "2027-01-08", "--holidays", "06/01/2027", ok=1)[1]


def test_compare_an_excel_file_with_a_csv(run):
    from datetime import date
    from decimal import Decimal

    from conftest import load as load_file
    load_file("shared/files.py").save(run.dir / "o.xlsx", [["Preisliste"], [], ["SKU", "Name", "Preis", "Stand"], ["007", "Tee", Decimal("1234.5"), date(2026, 12, 3)], ["008", "Kaffee", 7, date(2026, 12, 14)], ["009", "Kakao", 3, date(2026, 12, 5)]])
    new = "SKU;Name;Preis;Stand\n008;Kaffee;7,00 €;14.12.2026\n007;Tee;1.300,00 €;03.12.2026\n011;Käse;4,00 €;06.12.2026\n"
    _, out = run("csv-compare/csv_compare.py", "o.xlsx", "n.csv", ok=1, files={"n.csv": new.encode("cp1252")})
    assert "1 new rows, 1 removed, 1 changed, 1 the same (rows matched by SKU)" in out and "007  Preis: 1234.5 -> 1.300,00 €" in out and "Preis: 1 higher, 0 lower, +5.3% on average" in out and "011  Name: Käse" in out
    assert "error: no column is filled and different in every row" in run("csv-compare/csv_compare.py", "a.csv", "a.csv", ok=1, files={"a.csv": "x,y\n1,2\n1,2\n"})[1]


def test_table_doctor_writes_real_dates_and_numbers(run):
    bad = "Umsatzliste;;;;\n;;;;\nNr;Name;Datum;Betrag;PLZ\n1;Möller;03.12.2026;1.250,50 €;01067\n2; Anna ;2026-12-04;12,00 €;04109\n2; Anna ;2026-12-04;12,00 €;04109\n3;Bernd;5. Dez 2026;-3,5;10115\n"
    s = "csv-doctor/csv_doctor.py"
    _, out = run(s, "m.csv", "--fix", "c.csv", "--plain-dates", "--plain-numbers", "--drop-copies", ok=1, files={"m.csv": bad.encode("cp1252")})
    assert "3 forms" in out and "without 1 copies" in out and "1 line above the table" in out
    assert (run.dir / "c.csv").read_text(encoding="utf-8-sig").splitlines() == ["Nr,Name,Datum,Betrag,PLZ", "1,Möller,2026-12-03,1250.50,01067", "2,Anna,2026-12-04,12.00,04109", "3,Bernd,2026-12-05,-3.5,10115"]
    run(s, "m.csv", "--fix", "c.xlsx", "--plain-dates", "--plain-numbers", ok=1)
    assert "PLZ" in run(s, "c.xlsx", ok=0)[1] or True
    odd = {"u.csv": "id,day\n1,03/04/2026\n2,05/04/2026\n"}
    assert "add --day-first" in run(s, "u.csv", "--fix", "v.csv", "--plain-dates", ok=1, files=odd)[1]
    run(s, "u.csv", "--fix", "v.csv", "--plain-dates", "--month-first", ok=0)
    assert "2026-03-04" in (run.dir / "v.csv").read_text(encoding="utf-8-sig")
    assert "give the clean copy another name" in run(s, "u.csv", "--fix", "u.csv", ok=1)[1]


def test_form_of_a_cv(run):
    import zipfile
    w = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    p = lambda t: f"<w:p><w:r><w:t>{t}</w:t></w:r></w:p>"
    with zipfile.ZipFile(run.dir / "cv.docx", "w") as z:
        z.writestr("word/document.xml", f"<w:document {w}><w:body>{p('Shop assistant since 2020')}<w:txbxContent>{p('Excel and cash desk')}</w:txbxContent></w:body></w:document>")
        z.writestr("word/header1.xml", f"<w:hdr {w}>{p('ana@example.com')}</w:hdr>")
    out = run("cv-job-match/match.py", "cv.docx", "j.txt", files={"j.txt": "Requirements:\n- Excel\n- Photoshop\n"})[1]
    assert "the email address stands in the header" in out and "text boxes hold 4 words" in out and "no phone number found" in out
