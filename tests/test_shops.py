import csv
import re
from collections import Counter, defaultdict
from datetime import date, timedelta

from test_everyday import load


def test_break_even(run):
    _, out = run("break-even-planner/break_even.py", "--price", 25, "--cost", 14, "--fixed", 1200, "--target", 500, "--discount", 10, ok=0)
    assert "margin           44.0%" in out and "markup           78.6%" in out
    assert "to cover the costs: 110 units, 2,750.00 in sales, 5 a day" in out and "155 units" in out
    assert "sales must grow by 29%" in out
    assert "Every sale loses money" in run("break-even-planner/break_even.py", "--price", 10, "--cost", 12, "--fixed", 5, ok=1)[1]


LINES = "description,qty,unit_price,discount,line_total\nCable,3,3.33,,9.99\nLamp,1,20.00,10%,18.00\nTape,7,0.35,,2.45\n"


def test_invoice_right_and_rounding(run):
    _, out = run("invoice-math-check/invoice_check.py", "i.csv", "--tax", 15, "--subtotal", "30.44", "--tax-amount", "4.57", "--total", "35.01", ok=0, files={"i.csv": LINES})
    assert "The printed numbers are right." in out
    cents = "description,qty,unit_price\n" + "".join(f"x{i},1,0.10\n" for i in range(10))
    _, out = run("invoice-math-check/invoice_check.py", "c.csv", "--tax", 15, "--tax-amount", "0.20", "--total", "1.20", ok=0, files={"c.csv": cents})
    assert "rounded on every line" in out and "tax        0.15" in out


def test_invoice_wrong(run):
    bad = LINES.replace("2.45\n", "2.54\n")
    _, out = run("invoice-math-check/invoice_check.py", "i.csv", "--tax", 15, "--subtotal", "30.53", "--tax-amount", "4.58", "--total", "35.11", ok=1, files={"i.csv": bad})
    assert "Tape: 7 x 0.35 is 2.45, the invoice says 2.54" in out and "adds up the wrong line totals" in out and "follows from the wrong number" in out
    _, out = run("invoice-math-check/invoice_check.py", "i.csv", "--tax", 15, "--total", "30.44", ok=1, files={"i.csv": LINES})
    assert "the tax was left out" in out
    _, out = run("invoice-math-check/invoice_check.py", "i.csv", "--tax", 15, "--total", "53.01", ok=1)
    assert "digits may be swapped" in out
    _, out = run("invoice-math-check/invoice_check.py", "g.csv", "--tax", 19, "--tax-included", "--total", "119,00", ok=0, files={"g.csv": "description,qty,unit_price\nA,1,\"119,00\"\n"})
    assert "tax        19.00" in out


def test_prices(run):
    text = "name,price,cost\nTea,\"1,250\",900\nRice,5000,4900\nGum,250,100\nOdd,call us,1\n"
    code, out = run("price-list-updater/update_prices.py", "p.csv", "--change", "+8%", "--round", 250, "--cost-column", "cost", "--min-margin", 15, "-o", "n.csv", files={"p.csv": text})
    rows = list(csv.DictReader((run.dir / "n.csv").read_text(encoding="utf-8-sig").splitlines()))
    assert [r["price"] for r in rows] == ["1,250", "5500", "250", "call us"] and rows[0]["old_price"] == "1,250"
    assert code == 1 and "1 prices changed, 2 stayed the same" in out and "Rice" in out.split("WARNING")[1] and "lines of the file: 5" in out
    run("price-list-updater/update_prices.py", "s.csv", "--change", "-15%", "--ending", "0.99", "--only", "cat=Shoes", "-o", "s2.csv", ok=0,
        files={"s.csv": "name;cat;price\nA;Shoes;49,90\nB;Bags;10,00\n"})
    assert (run.dir / "s2.csv").read_text(encoding="utf-8-sig").splitlines()[1:] == ["A;Shoes;41,99;49,90", "B;Bags;10,00;10,00"]


def test_reorder(run):
    start, rows = date(2026, 9, 1), ["date,product,quantity"]
    for i in range(100):
        d = start + timedelta(i)
        rows += [f"{d},Tea,2", f"{d},Bread,{10 if i % 7 == 0 else 1}"]
    rows.append(f"{start + timedelta(98)},New,1")
    stock = "product,stock,on_order\nTea,10,0\nBread,500,0\nNew,1,0\nDust,9,0\n"
    _, out = run("reorder-planner/reorder.py", "s.csv", "--stock", "k.csv", "--lead-days", 7, "--cover-days", 30, ok=0, files={"s.csv": "\n".join(rows), "k.csv": stock})
    assert "Tea | 2.00 | 10 | 5 | 14 | 64 | ORDER NOW" in out
    assert "Bread" in out and "| 17 | - |" in out and "too little data" in out and "no sales in the file" in out


def test_iban(run):
    s = "iban-check/iban.py"
    for good in ("DE89 3704 0044 0532 0130 00", "GB82 WEST 1234 5698 7654 32", "iq98nbiq850123456789012", "FR14 2004 1010 0505 0001 3M02 606"):
        assert "well formed" in run(s, good, ok=0)[1]
    for bad, why in (("DE89 3704 0044 0532 0130 01", "check digits"), ("DE89 3704 0044 0532 0130 0", "too few"), ("ZZ12 3456 7890 1234", "not a country"), ("DE89 3704 0044 0532 013O 00", "wrong place")):
        assert why in run(s, bad, ok=1)[1]
    _, out = run(s, "c.csv", ok=1, files={"c.csv": "id;iban\n1;DE89370400440532013000\n2;DE89370400440532013001\n3;DE89 3704 0044 0532 0130 00\n4;\n"})
    assert "line 3: DE89...01" in out and re.search("line 4: .* same number as line 2", out) and "4 rows, 1 wrong, 1 empty" in out


def test_sms(run):
    m = load("sms-length-check/scripts/sms_length.py")
    assert m.parts("a" * 160)[1:3] == (160, 1) and m.parts("a" * 161)[2] == 2 and m.parts("a" * 306)[2] == 2 and m.parts("a" * 307)[2] == 3
    assert m.parts("م" * 70)[2] == 1 and m.parts("م" * 71)[2] == 2 and m.parts("😀" * 35)[2] == 1 and m.parts("😀" * 36)[2] == 2
    assert m.parts("a" * 152 + "€" + "a" * 152)[2] == 3  # the euro sign needs two places and is never split
    _, out = run("sms-length-check/sms_length.py", "It’s ready – come “today” " + "x" * 120, "--price", "0.05", "--people", 1000, ok=0)
    assert out.startswith("3 parts, 150.00 for 1,000 people") and "with the replacements: 1 part, 50.00" in out


def test_shifts_break_no_rule(run):
    team = "name,max_shifts,days_off,shifts\nAli,,fri,\nSara,8,sun;2027-01-12,\nOmar,,,morning\nMona,,,\nZaid,,sat,\n"
    _, out = run("shift-planner/plan_shifts.py", "t.csv", "--from", "2027-01-03", "--to", "2027-01-30", "--shifts", "morning,evening", "--need", "1,1", "--closed", "fri", "-o", "p.csv", ok=0, files={"t.csv": team})
    rows = list(csv.DictReader((run.dir / "p.csv").read_text(encoding="utf-8-sig").splitlines()))
    who = {date.fromisoformat(r["date"]): (r["morning"].split(", "), r["evening"].split(", ")) for r in rows}
    assert len(who) == 24 and all(d.weekday() != 4 for d in who)
    count, works = Counter(), defaultdict(set)
    for d, (m, e) in who.items():
        assert not set(m) & set(e) and "OPEN" not in str(m + e) and "Omar" not in e
        assert not set(m) & set(who.get(d - timedelta(1), ([], []))[1])
        for n in m + e:
            count[n] += 1
            works[n].add(d)
    assert count["Sara"] <= 8 and not any(d.weekday() == 6 or d == date(2027, 1, 12) for d in works["Sara"]) and not any(d.weekday() == 5 for d in works["Zaid"])
    assert all(not all(d - timedelta(k) in days for k in range(6)) for days in works.values() for d in days)
    assert max(count.values()) - min(count.values()) <= 5
    code, out = run("shift-planner/plan_shifts.py", "one.csv", "--from", "2027-01-04", "--to", "2027-01-10", ok=1, files={"one.csv": "name\nAli\n"})
    assert "stay open" in out and "already works that day" in out


def test_bank_numbers_in_a_list_with_other_names(run):
    _, out = run("iban-check/iban.py", "k.csv", "--out", "r.csv", ok=1, files={"k.csv": "Kunde;Konto\nA;DE89 3704 0044 0532 0130 00\nB;DE89 3704 0044 0532 0130 01\nC;\n"})
    rows = list(csv.reader((run.dir / "r.csv").read_text(encoding="utf-8-sig").splitlines(), delimiter=";"))
    assert "(column Konto)" in out and rows[0] == ["Kunde", "Konto", "result"] and rows[1][2] == "well formed" and rows[2][2].startswith("WRONG: the check digits") and rows[3][2] == "empty"
    assert "no column holds bank numbers. The file has: a, b" in run("iban-check/iban.py", "x.csv", ok=1, files={"x.csv": "a,b\n1,2\n"})[1]


def test_reorder_from_one_workbook(run):
    from conftest import load as load_file
    sales = [["Umsatz 2026"], ["Datum", "Artikel", "Menge"]] + [[date(2026, 11, 1) + timedelta(i), name, 3] for i in range(30) for name in ("Tee", "tee " if i % 2 else "Kaffee")]
    files = load_file("shared/files.py")
    files.save(run.dir / "s.xlsx", sales)
    files.save(run.dir / "l.xlsx", [["Artikel", "Bestand"], ["TEE", 10], ["Kaffee", 500], ["Milch", 3]])
    _, out = run("reorder-planner/reorder.py", "s.xlsx", "--stock", "l.xlsx", "--columns", "date=Datum, product=Artikel, quantity=Menge, stock=Bestand", "--lead-days", 7, "-o", "o.csv", ok=0)
    assert re.search(r"Tee \| 4\.50 \| 10 \| 2 \|.*ORDER NOW", out) and "Milch | - | 3" in out and "tee" not in out
    assert (run.dir / "o.csv").read_text(encoding="utf-8-sig").splitlines()[1].startswith("Tee,4.5,10")


def test_shifts_with_busy_days_and_weekly_limits(run):
    team = "Name,max week,days_off,shifts\nAna,5,tue,\nBen,3,,Morning\nCleo,5,,\nDina,4,2027-01-09,\nEmil,5,,\n"
    _, out = run("shift-planner/plan_shifts.py", "t.csv", "--from", "2027-01-04", "--to", "2027-01-17", "--need", "1,1", "--need-on", "sat=2,2", "--need-on", "2027-01-15=0,1", "--closed", "sun", ok=0, files={"t.csv": team})
    plan = {r[0]: [x.split(", ") if x else [] for x in r[2:]] for r in (line.split(" | ") for line in out.splitlines() if re.match(r"20\d\d-", line))}
    assert [len(x) for x in plan["2027-01-16"]] == [2, 2] and [len(x) for x in plan["2027-01-15"]] == [0, 1] and [len(x) for x in plan["2027-01-14"]] == [1, 1]
    for name, most in (("Ana", 5), ("Ben", 3), ("Dina", 4)):
        days = sorted(date.fromisoformat(d) for d, shifts in plan.items() if any(name in s for s in shifts))
        assert all(sum(0 <= (x - d).days < 7 for x in days) <= most for d in days), (name, days)


def test_one_message_for_every_customer(run):
    _, out = run("sms-length-check/sms_length.py", "Hi {Name}, your order {order no} is ready. Please collect it before Friday evening at our shop.", "--table", "c.csv", "--price", "0.05", "--out", "m.csv", ok=0,
                 files={"c.csv": "name;phone;Order-No\nAna;1;7\nŁukasz Wiśniewski;2;8\n;3;9\n"})
    assert "3 messages, 4 parts, 0.20" in out and "line 3 needs 2" in out and "missing on lines 4" in out
    assert "Hi Ana, your order 7 is ready." in (run.dir / "m.csv").read_text(encoding="utf-8-sig")
    assert "the table has no column city" in run("sms-length-check/sms_length.py", "{city}", "--table", "c.csv", ok=1)[1]


def test_invoice_with_the_columns_of_the_sender(run):
    lines = "Rechnung 17;;;\nPos;Menge;Einzelpreis;Summe\nStuhl;2;1.250,50;2.501,00\nLieferung;;;\nTisch;1;0,5;0,50\n"
    _, out = run("invoice-math-check/invoice_check.py", "l.csv", "--columns", "qty=Menge, unit_price=Einzelpreis, line_total=Summe", "--tax", 19, "--total", "2.976,79", ok=0, files={"l.csv": lines})
    assert "2 lines" in out and "2,976.79" in out and "left out line 4: Lieferung" in out
