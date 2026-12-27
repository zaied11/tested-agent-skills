"""Skills that prove something by running it: the strength of tests, the smallest failing input, sources of a text."""
import json
import re
import shutil
import subprocess

import pytest
from conftest import ROOT, load

SHOP = '''"""Shipping costs."""


def cost(weight: float, total: float, express: bool = False) -> float:
    if weight <= 0:
        raise ValueError("weight")
    if total >= 50 and not express:
        return 0
    price = 4 if weight < 2 else 4 + (weight - 2) * 1.5
    return round(price * 2 if express else price, 2)


def label(name, city):
    return name + ", " + city
'''
WEAK = "import shop\n\n\ndef test_cost():\n    shop.cost(1, 10)\n    shop.cost(5, 60)\n    shop.cost(5, 10, True)\n"
STRONG = '''import shop


def test_cost():
    for w, t, e, want in [(1, 10, False, 4), (2, 10, False, 4), (4, 10, False, 7), (1.9, 49.99, False, 4), (1, 50, False, 0), (1, 50, True, 8), (4, 10, True, 14), (2.123, 1, False, 4.18), (0.1, 1, False, 4)]:
        assert shop.cost(w, t, e) == want
    for w in (0, -1):
        try:
            shop.cost(w, 5)
            assert False
        except ValueError:
            pass


def test_label():
    assert shop.label("Ana", "Rome") == "Ana, Rome"
'''


def test_strength_of_weak_and_strong_tests(run):
    code, out = run("test-strength-check/test_strength.py", ".", "--code", "shop.py", "--test", "python3 test_run.py", "--jobs", "2",
                    files={"shop.py": SHOP, "test_shop.py": WEAK, "test_run.py": "import test_shop\nfor n in dir(test_shop):\n    if n.startswith('test_'):\n        getattr(test_shop, n)()\n"}, ok=1)
    assert "label() is never called by the tests" in out and "test_cost never checks anything" in out and "no test uses the exact limit" in out
    weak = int(re.search(r"\((\d+)%\)", out)[1])
    code, out = run("test-strength-check/test_strength.py", ".", "--code", "shop.py", "--test", "python3 test_run.py", files={"test_shop.py": STRONG})
    strong = int(re.search(r"\((\d+)%\)", out)[1])
    assert weak < 40 and strong > 85, (weak, strong)
    assert (run.dir / "shop.py").read_text(encoding="utf-8") == SHOP, "the code of the user must stay as it was"


def test_strength_needs_passing_tests(run):
    code, out = run("test-strength-check/test_strength.py", ".", "--code", "shop.py", "--test", "python3 -c \"raise SystemExit('broken')\"", files={"shop.py": SHOP})
    assert code == 1 and "do not pass in a fresh copy" in out and "broken" in out
    code, out = run("test-strength-check/test_strength.py", ".", "--code", "nothing.py", "--test", "true")
    assert code == 1 and "no code found" in out


def test_strength_on_changed_lines(run):
    git = lambda *w: subprocess.run(["git", "-C", str(run.dir), "-c", "user.name=t", "-c", "user.email=t@example.com", *w], check=True, capture_output=True)
    (run.dir / "shop.py").write_text(SHOP, encoding="utf-8")
    git("init", "-q", "-b", "main")
    git("add", ".")
    git("commit", "-qm", "a")
    (run.dir / "shop.py").write_text(SHOP + "\n\ndef tax(net):\n    return net * 0.2\n", encoding="utf-8")
    code, out = run("test-strength-check/test_strength.py", ".", "--changed", "main", "--test", "python3 -c \"import shop; shop.tax(5)\"", ok=1)
    assert "return net * 0.2" in out and "weight" not in out


def test_changes_keep_the_program_readable():
    m = load("plugins/developers/skills/test-strength-check/scripts/test_strength.py")
    seen = 0
    for f in sorted((ROOT / "plugins").glob("*/skills/*/scripts/*.py"))[::3]:
        text = f.read_text(encoding="utf-8")
        for b in m.in_python(f.name, text)[::25]:
            compile(text[:b.start] + b.new + text[b.end:], f.name, "exec")
            seen += 1
    assert seen > 200
    js = "const a = (b) => { return b > 1 && /x=\\/+/.test('a + b'); };\n// a < b\nfunction f(x) { return `${x} + 1`; }\nconst l = new Map<string, number>();\n"
    assert {(b.new, js[b.start:b.end]) for b in m.in_others("a.ts", js, ".ts") if b.what == ""} == {(">=", ">"), ("||", "&&"), ("2", "1")}


@pytest.mark.skipif(not shutil.which("node"), reason="needs node")
def test_strength_in_javascript(run):
    files = {"package.json": '{"type": "module"}', "cart.js": "export function total(items) {\n  let sum = 0;\n  for (const i of items) {\n    if (i.qty <= 0) continue;\n    sum += i.price * i.qty;\n  }\n  return sum;\n}\n",
             "check.js": "import { total } from './cart.js';\nif (total([{ price: 5, qty: 2 }]) !== 10) process.exit(1);\n"}
    code, out = run("test-strength-check/test_strength.py", ".", "--code", "cart.js", "--test", "node check.js", files=files, ok=1)
    assert "cart.js:4" in out and "<= → <" in out and "cart.js:5" not in out


READ = "import csv, sys\nfor r in csv.DictReader(open(sys.argv[1])):\n    float(r['price'])\n"


def runs(out):
    return int(re.search(r"after (\d+) runs|in (\d+) runs", out)[1] or re.search(r"in (\d+) runs", out)[1])


def test_shrink_a_table(run):
    rows = [f"{i},pen,{i}.50,2026-01-05" for i in range(1, 2001)]
    rows[1371] = "1372,pen,12.5O,2026-01-05"
    code, out = run("bug-shrinker/bug.py", "shrink", "a.csv", "--test", "python3 read.py {}", files={"a.csv": "id,name,price,date\n" + "\n".join(rows) + "\n", "read.py": READ}, ok=0)
    assert (run.dir / "a.small.csv").read_text() == "price\n12.5O\n" and "it stood in: row 1373" in out
    assert runs(out) < 60, "2,000 rows, one after the other, would take 2,000 runs"


def test_shrink_json_text_and_code(run):
    data = {"shop": "A", "orders": [{"id": i, "items": [{"sku": "x", "qty": 1 + j} for j in range(3)], "note": "n" * 30} for i in range(200)]}
    data["orders"][133]["items"][2]["qty"] = 0
    code, out = run("bug-shrinker/bug.py", "shrink", "a.json", "--test", "python3 b.py {}", files={
        "a.json": json.dumps(data), "b.py": "import json, sys\nfor o in json.load(open(sys.argv[1]))['orders']:\n    for i in o['items']:\n        1 / i['qty']\n"}, ok=0)
    assert json.loads((run.dir / "a.small.json").read_text()) == {"orders": [{"items": [{"qty": 0}]}]} and "orders[133].items[2].qty" in out
    text = "a line\n" * 700 + "START here\n" + "b line\n" * 500 + "END there\n" + "c\n" * 90
    code, out = run("bug-shrinker/bug.py", "shrink", "t.txt", "--out", "s.txt", "--test", "python3 c.py {}", files={"t.txt": text, "c.py": "import sys\nt = open(sys.argv[1]).read()\ni = t.find('START')\nassert not (i >= 0 and 'END' in t[i:])\n"}, ok=0)
    assert (run.dir / "s.txt").read_text() == "STARTEND" and "line 701, line 1202" in out and (run.dir / "t.txt").read_text() == text


def test_shrink_says_when_it_cannot(run):
    code, out = run("bug-shrinker/bug.py", "shrink", "a.txt", "--test", "python3 -c \"print('fine')\" {}", files={"a.txt": "x"})
    assert code == 1 and "the command succeeds" in out
    code, out = run("bug-shrinker/bug.py", "shrink", "a.txt", "--test", "python3 -c \"raise ValueError\" {}")
    assert code == 1 and "an empty file fails in the same way" in out
    code, out = run("bug-shrinker/bug.py", "shrink", "a.txt", "--test", "python3 -c \"raise SystemExit('other trouble')\" {}", "--says", "KeyError")
    assert code == 1 and "does not stand in the output" in out


def test_shrink_a_program_that_hangs(run):
    code, out = run("bug-shrinker/bug.py", "shrink", "a.txt", "--hangs", "1", "--test", "python3 h.py {}", files={"a.txt": "one\ntwo\nLOOP\nthree\n" * 1, "h.py": "import sys, time\nif 'LOOP' in open(sys.argv[1]).read():\n    time.sleep(30)\n"}, ok=0)
    assert (run.dir / "a.small.txt").read_text() == "LOOP"


def test_first_bad_commit(run):
    git = lambda *w: subprocess.run(["git", "-C", str(run.dir), "-c", "user.name=t", "-c", "user.email=t@example.com", *w], check=True, capture_output=True, text=True).stdout
    git("init", "-q", "-b", "main")
    for i in range(1, 41):
        (run.dir / "a.py").write_text(f"x = {i}\nanswer = {42 if i < 27 else 41}\n")
        git("add", "a.py")
        git("commit", "-qm", f"change {i}")
        if i == 2:
            git("tag", "v1")
    (run.dir / "a.py").write_text("work in progress")
    code, out = run("bug-shrinker/bug.py", "first", "--good", "v1", "--test", "python3 -c \"import a; assert a.answer == 42\"", ok=0)
    assert "change 27" in out and runs(out) <= 8 and (run.dir / "a.py").read_text() == "work in progress" and git("worktree", "list").count("\n") == 1
    code, out = run("bug-shrinker/bug.py", "first", "--good", "nowhere", "--test", "true")
    assert code == 1 and "git does not know nowhere" in out


def test_which_items(run):
    code, out = run("bug-shrinker/bug.py", "which", "items.txt", "--test", "python3 w.py {} victim", files={"items.txt": "\n".join(f"t{i}" for i in range(64)), "w.py": "import sys\nassert not ('t7' in sys.argv and 't51' in sys.argv)\n"}, ok=0)
    assert "2 of 64 items are enough" in out and re.findall(r"^  (t\d+)$", out, re.M) == ["t7", "t51"] and runs(out) < 64


def test_repeat(run):
    files = {"r.py": "import pathlib\np = pathlib.Path('n')\nn = int(p.read_text()) if p.exists() else 0\np.write_text(str(n + 1))\nif n % 4 == 0:\n    raise KeyError(n)\n"}
    code, out = run("bug-shrinker/bug.py", "repeat", "--times", "20", "--test", "python3 r.py", files=files, ok=1)
    assert "5 of 20 runs failed" in out and "5 times: exit code 1, KeyError" in out and "11 good runs in a row" in out
    code, out = run("bug-shrinker/bug.py", "repeat", "--times", "30", "--test", "python3 -c \"\"", ok=0)
    assert "less than 10.0% of all runs" in out


SOURCES = {
    "sources/report.md": """# Annual report
Sales rose from 2.4 million euros in 2025 to 3.0 million euros in 2026. The company employs 1,284 people in 12 countries.
The new plant in Leipzig opened on 5 March 2026. "We did not expect such a demand in the first year," said the director, Marta Klein.
The survey asked 3,214 customers; 81.4% were satisfied. Energy use fell by 7.5 percent.
""",
    "sources/news.txt": "افتتح المصنع الجديد في ٥ مارس ٢٠٢٦، ويعمل فيه ٤٥٠ موظفًا. بلغت الاستثمارات ١٢ مليون يورو.\n新工厂投资1.2亿元，员工4500人。\n",
}


def trace(run, text, *more, name="r.md"):
    return run("source-tracer/trace.py", name, "sources", *more, files={**SOURCES, name: text})


def test_trace_right_and_wrong(run):
    code, out = trace(run, """1. Sales grew 25% to 3 million euros. The company has about 1,300 employees in 12 countries.
2. The plant in Leipzig opened on 6 March 2026 and employs 540 people.
3. The director said: "We did not expect so much demand in the first year". She also said "we will build two more plants next year".
4. Of 3.214 customers, 81,4 % were satisfied and energy use fell by 8.5%.
5. بلغت الاستثمارات ١٢ مليون يورو ويعمل في المصنع ٤٥٠ موظفًا.
""", "--out", "checked.html")
    assert code == 1 and "has 2026-03-05" in out
    for part in ("6 March 2026\n           no source has this date", "540\n", "we will build two more plants next year\n           no source has these words", "8.5%\n           no source has this number; report.md, line 4 has 7.5 percent",
                 '"so much" ← "such a"', "WORKED OUT line 1: 25%", "7 found (1 rounded), 1 worked out, 0 in another context, 1 changed, 4 not found"):
        assert part in out, part + "\n" + out
    page = (run.dir / "checked.html").read_text(encoding="utf-8")
    assert page.count('<mark class="missing"') == 5 and "http" not in page.replace("http-equiv", "")


@pytest.mark.parametrize("text", [
    "The plant opened on 05.03.2026 with 3.0 million euros of sales in 2026.", "El 5 de marzo de 2026 abrió la planta de Leipzig.", "Am 5. März 2026 wurde das Werk in Leipzig eröffnet.", "Leipzig: March 5, 2026.",
    'Klein: „We did not expect such a demand […] first year“.', "«we did not expect such a demand in the first year»", "1 284 people work in 12 countries.", "投资为1.2亿元，员工4500人。", "The survey asked 3214 customers, and 81.4 per cent were satisfied.",
    "See section 4.2, [17] and https://example.com/2041/77. Step 3: `x = 991`."])
def test_trace_other_ways_of_writing(run, text):
    code, out = trace(run, text)
    assert code == 0 and "0 changed, 0 not found" in out, out


def test_trace_a_number_from_another_context(run):
    code, out = trace(run, "The average age of all managers in the northern region is 81.4 years, as doctors confirm.")
    assert code == 1 and "in another context" in out and "LOOK" in out, out
