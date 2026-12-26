"""Tables saved by Excel in other countries: semicolons, decimal commas, Arabic digits, and files that are damaged."""
import shlex
from decimal import Decimal

import pytest
from test_docs import CASES, SAMPLES
from test_everyday import load

NUMBERS = ["shared-expenses-settler/scripts/settle.py", "decision-matrix/scripts/decide.py", "reorder-planner/scripts/reorder.py",
           "invoice-math-check/scripts/invoice_check.py", "price-list-updater/scripts/update_prices.py"]


@pytest.mark.parametrize("script", NUMBERS)
def test_numbers(script):
    m = load(script)
    for text, comma, value in (("1,250.50", False, "1250.5"), ("1.250,50", False, "1250.5"), ("49,90", False, "49.9"), ("1,250", False, "1250"), ("1,250", True, "1.25"),
                               ("1.250", False, "1.25"), ("1.250", True, "1250"), ("1.250.000", False, "1250000"), ("1,250,000", True, "1250000"), ("-3", False, "-3"), ("٢٫٥", False, "2.5"), ("١٬٢٥٠", False, "1250")):
        assert m.number(text, comma) == Decimal(value), (text, comma)
    assert m.decimal_comma(["49,90", "1.200"], ",") and m.decimal_comma(["1.200", "900"], ";") and not m.decimal_comma(["1.20", "900"], ";")
    assert not m.decimal_comma(["1,200", "900"], ",") and not m.decimal_comma(["0.750", "1.200"], ";") and not m.decimal_comma(["1.200"], ",")


def test_european_tables(run):
    _, out = run("shared-expenses-settler/settle.py", "a.csv", ok=0, files={"a.csv": 'paid_by;amount;for\nAli;100,50;\nSara;1.020,25;"Ali:2;Sara:1"\n'})
    assert "Ali pays Sara 629.92" in out and "1,120.75 in total" in out
    _, out = run("decision-matrix/decide.py", "b.csv", files={"b.csv": 'criterion,weight,better,A,B\nsalary,5,high,"1,200",900\n'})
    assert out.startswith("1. A: 10.00")
    _, out = run("price-list-updater/update_prices.py", "c.csv", "--change", "+10%", "-o", "new.csv", ok=1,
                 files={"c.csv": 'name;price\nShoe;49,90 €\nHat;€ 1.200\nSet;3 for 20 €\nCoat;1 200,00\n'})
    new = (run.dir / "new.csv").read_text(encoding="utf-8-sig").splitlines()
    assert new[1:] == ["Shoe;54,89 €;49,90 €", "Hat;€ 1.320;€ 1.200", "Set;3 for 20 €;3 for 20 €", "Coat;1 320,00;1 200,00"] and "file: 4" in out
    _, out = run("invoice-math-check/invoice_check.py", "d.csv", "--tax", "19", "--total", "1546,76", ok=0, files={"d.csv": "description;qty;unit_price\nChair;2;49,90\nTable;1;1.200\n"})
    assert "subtotal   1,299.80" in out
    _, out = run("reorder-planner/reorder.py", "e.csv", "--stock", "f.csv", "--lead-days", "7", files={"e.csv": "date;product;quantity\n01.11.2026;Pen;3,5\n30.11.2026;Pen;3\n", "f.csv": "product;stock\nPen;10\n"})
    assert "error" not in out and "Pen" in out
    both = {"e.csv": "date,product,quantity\n03/04/2026,Pen,3\n"}
    assert "from 2026-04-03" in run("reorder-planner/reorder.py", "e.csv", "--lead-days", "7", ok=0, files=both)[1]
    out = run("reorder-planner/reorder.py", "e.csv", "--lead-days", "7", "--month-first", ok=0, files=both)[1]
    assert "from 2026-03-04" in out and "could be" not in out


def test_line_breaks_inside_cells_survive(run):
    run("price-list-updater/update_prices.py", "c.csv", "--change", "+1", "-o", "new.csv", ok=0, files={"c.csv": 'name,price\n"two\nlines",5\n'})
    assert '"two\nlines",6,5' in (run.dir / "new.csv").read_text(encoding="utf-8-sig")


def test_one_shift(run):
    _, out = run("shift-planner/plan_shifts.py", "t.csv", "--from", "2027-01-03", "--to", "2027-01-06", "--shifts", "day", files={"t.csv": "name\nAli\nSara\n"})
    assert "name | shifts | weekend" in out


BROKEN = {"missing": None, "empty": b"", "latin-1": b"na\xefve,caf\xe9\n1,2\n", "utf-16": "a,b\n1,2\n".encode("utf-16"), "binary": bytes(range(256)) * 3}


@pytest.mark.parametrize("kind", BROKEN)
def test_damaged_files_get_a_clear_message(kind, tmp_path, run):
    """No script may crash on a missing, empty or wrongly saved file."""
    for name, command in CASES:
        if "talk.mp4" in command or not SAMPLES.get(name):
            continue
        words = shlex.split(command)
        for f in tmp_path.rglob("*"):
            if f.is_file():
                f.unlink()
        files = dict(SAMPLES[name])
        first = next(iter(files))
        if BROKEN[kind] is None:
            del files[first]
        else:
            files[first] = BROKEN[kind]
        run(f"{name}/{words[1].split('/')[1]}", *words[2:], files=files)  # fails on a traceback
