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
