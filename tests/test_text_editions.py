"""The text editions in directory/deploy, shop, home, desk and pages: their tables are up to date, and whoever follows only the written rules gets what the
programs give."""
import json
import random
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone

import pytest

from conftest import ROOT, SKILLS
from test_directory import load, program, rows, section

EDITIONS = {"deploy": 8, "shop": 8, "home": 8, "desk": 11, "pages": 9}
PAGES = {p.parent.name: p.read_text(encoding="utf-8") for e in EDITIONS for p in (ROOT / "directory" / e).glob("skills/*/SKILL.md")}
UTC = timezone.utc


def book(skill, name):
    [path] = (ROOT / "directory").glob(f"*/skills/{skill}/references/{name}.md")
    return path.read_text(encoding="utf-8")


def all_tables(text):
    """The rows of every table in a text, one list for each table."""
    return [rows(part) for part in re.findall(r"(?:^\|.*\n)+", text + "\n", re.M)]


def marked(text):
    """Everything between single backticks."""
    return re.findall(r"`([^`\n]+)`", text)


@pytest.mark.parametrize("edition", EDITIONS)
def test_only_text_and_pictures(edition):
    folder = ROOT / "directory" / edition
    for f in (p for p in folder.rglob("*") if p.is_file()):
        data = f.read_bytes()
        assert len(data) < 256 * 1024, f
        if f.suffix != ".png":
            assert f.suffix in (".md", ".json", ".txt") or f.name == "LICENSE", f
            assert not data.startswith(b"#!") and b"\0" not in data and data.decode("utf-8"), f
    assert (folder / "LICENSE").read_bytes() == (ROOT / "LICENSE").read_bytes()
    about = json.loads((folder / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    for link in ("documentationUrl", "privacyPolicyUrl"):
        assert (ROOT / about[link].split("/blob/main/")[1]).exists(), link
    pages = {p.parent.name: p.read_text(encoding="utf-8") for p in folder.glob("skills/*/SKILL.md")}
    assert len(pages) == EDITIONS[edition] and not set(pages) & set(SKILLS), "npx skills finds skills by name, so a text edition needs names of its own"
    for name, page in pages.items():
        front = page.split("---\n")[1]
        assert re.findall(r"^(\w[\w-]*):", front, re.M) == ["name", "description"] and f"name: {name}\n" in front
        assert 80 <= len(re.search(r'description: "(.*)"', front)[1]) <= 260, name
        assert not re.search(r"scripts/|\brun\b|\bexecute\b|\binstall\b(?! |ing|ed|s)", page), f"{name}: the text edition has no programs and runs none"
        there = {f.name for f in (folder / "skills" / name).glob("references/*")}
        assert set(re.findall(r"`references/([^`]+)`", page)) == there, name
        assert max(map(len, re.sub(r"```.*?```|^[|>].*$", "", page.split("---\n", 2)[2], flags=re.S | re.M).split("\n"))) <= 165, name
    text = (folder / "README.md").read_text(encoding="utf-8")
    assert set(re.findall(r"^- \*\*([\w-]+)\*\*: ", text, re.M)) == set(pages) and text.count('\n- "') >= 3


def test_tables_are_up_to_date():
    for name, text in load(ROOT / "make_text_tables.py").tables().items():
        assert (ROOT / name).read_text(encoding="utf-8") == text, f"{name}: run python make_text_tables.py"


# --- deploy


def cron_runs(line, start, count, zone=UTC):
    m = program("cron-explainer", "cron")
    raw = line.split()
    return m.runs(raw, [m.field(x, *f) for x, f in zip(raw, m.FIELDS)], start - timedelta(seconds=1), zone, count)[0]


def test_cron_lines():
    m, page = program("cron-explainer", "cron"), PAGES["cron-lines"]
    values = lambda x, which: sorted(m.field(x, *m.FIELDS[which]))
    signs = {r[0].strip("`"): r[2] for r in all_tables(page)[1]}
    for shape, which in (("a,b", 0), ("a-b", 4), ("*/n", 0), ("a-b/n", 1), ("a/n", 0)):
        example, said = signs[shape].split(":")
        assert values(marked(example)[0], which) == [int(x) for x in re.findall(r"\d+", said)], shape
    for short, line in re.findall(r"`(@\w+)` is `([^`]+)`", page):
        assert m.SHORT[short] == line
    start = datetime(2027, 1, 1, tzinfo=UTC)
    for size, step, gap in ((60, 7, 4), (24, 5, 4)):
        assert size % step == gap and max(range(0, size, step)) + gap == size
    assert [n for n in range(1, 31) if 60 % n == 0] == [1, 2, 3, 4, 5, 6, 10, 12, 15, 20, 30] and [n for n in range(1, 13) if 24 % n == 0] == [1, 2, 3, 4, 6, 8, 12]
    either = [t for t in cron_runs("0 9 13 * 5", start, 60) if t.month == 1]
    assert {t.day for t in either} == {13, 1, 8, 15, 22, 29}
    assert len({t for t in cron_runs("0 0 31 * *", start, 7) if t.year == 2027}) == 7 and cron_runs("0 0 30 2 *", start, 1) == []
    first = [t.day for t in cron_runs("30 6 1-7 * 1", start, 40) if (t.year, t.month) == (2027, 1)]
    assert first == [1, 2, 3, 4, 5, 6, 7, 11, 18, 25] and "ten times instead of once" in page
    table = all_tables(page)[-1]
    times = cron_runs("0 9-17/4 * * 1-5", datetime(2027, 1, 1, 10, tzinfo=UTC), 5)
    assert [(f"{t:%A} {t.day} {t:%B, %H:%M}", f"{t + timedelta(hours=5):%H:%M}") for t in times] == [tuple(r) for r in table]


def test_env_files():
    m, page = program("env-file-check", "env_check"), PAGES["env-files"]
    kinds = {"JavaScript, TypeScript": ".ts", "Python": ".py", "Dart": ".dart", "Go": ".go", "PHP": ".php", "Ruby": ".rb", "Java, Kotlin": ".java", "C#": ".cs", "Rust": ".rs", "Prisma": ".prisma"}
    table = {r[0]: marked(r[1]) for r in all_tables(page)[0]}
    assert set(kinds) == set(table) - {"Docker Compose, shell, workflows"}
    for language, suffix in kinds.items():
        pattern = next(rx for suffixes, rx in m.RULES if suffix in suffixes)
        for way in table[language]:
            if way in ("process", "import.meta", "Bun"):
                way += ".env.NAME"
            assert way == "env.NAME" or re.search(pattern, way.replace("environ", "os.environ") if language == "Python" else way), (language, way)
    example = page.split("## Example\n")[1]
    code, env, sample = (set(re.findall(r"`([A-Z_]{5,})`", part)) for part in re.split(r"In `\.env` are|In the\nexample are", example.split("\n\n")[0] if example[0] != "\n" else example.split("\n\n")[0]))
    assert code - env == {"SMTP_PASS"} and env - code == {"SMTP_PASSWORD"} and code - sample == {"SMTP_PASS", "VITE_MAP_KEY"} and sample - code - env == {"OLD_CACHE"}


def test_flutter_right_to_left():
    m, page = program("flutter-rtl-check", "flutter_rtl_check"), PAGES["flutter-right-to-left"]
    kinds = set()
    for found, better in all_tables(page)[0]:
        if re.match(r"`(EdgeInsets|Alignment|TextAlign)\b", found) and "right: 8)" not in found.replace("only(right: 8)", ""):
            hits = m.check(f"var x = {marked(found)[0]};")
            assert len(hits) == 1, found
            kinds.add(hits[0]["kind"])
        for x in marked(better)[:1]:
            assert m.check(f"var x = {x};") == [], better
    assert kinds == set(m.ADVICE)
    before, after = re.findall(r"```dart\n(.*?)```", page, re.S)
    assert len(m.check(before)) == 3 and "Three places" in page and m.check(after) == []


def test_invisible_characters():
    m, page = program("hidden-character-scan", "scan_hidden"), PAGES["invisible-characters"]
    numbers = [int(x) for x in re.search(r"^`([\d ]+)`$", page, re.M)[1].split()]
    text = "".join(map(chr, numbers))
    assert len(text) == 12 and m.cleaned(text) == "Müller GmbH" and len("Müller GmbH") == 11
    assert [ord(text[i]) for i, kind, _ in m.scan(text) if kind == "odd"] == [160, 8203]
    parts = re.split(r"^## ", book("invisible-characters", "signs"), flags=re.M)[1:]
    for part in parts:
        kind = part.split(":")[0].lower()
        for row in rows(part) if "|---" in part and "letters of another" not in part else []:
            c = chr(int(row[0]))
            assert f"U+{ord(c):04X}" == row[1] and [k for _, k, _ in m.scan(f"ab{c}cd")] == [{"odd": "odd", "danger": "DANGER"}[kind]], row
            if kind == "odd":
                assert m.cleaned(f"ab{c}cd") == {"a normal space": "ab cd", "a line break": "ab\ncd", "nothing": "abcd"}[row[3]], row
    seen = set()
    for latin, number, cyrillic, greek in rows(parts[-1]):
        assert ord(latin) == int(number)
        for x in re.findall(r"\d+", f"{cyrillic} {greek}"):
            seen.add(chr(int(x)))
            assert any(k == "DANGER" for _, k, _ in m.scan(f"wxz{chr(int(x))}wz")), x
    assert seen <= m.TWINS and {c for c in m.TWINS if ord(c) > 127} - seen <= set("ЗҺ")


def test_log_reading():
    m, page = program("log-summary", "log_summary"), PAGES["log-reading"]
    lines = re.search(r"```\n(.*?)```", page, re.S)[1].strip().split("\n")
    groups = {}
    for x in lines:
        groups.setdefault(m.shape(x), []).append(m.when(x))
    told = [(int(r[1]), r[2]) for r in all_tables(page)[-1]]
    assert [(len(v), f"{min(v):%H:%M:%S}") for v in groups.values()] == told
    assert (groups[m.shape(lines[4])][0] - groups[m.shape(lines[2])][0]).seconds == 24
    assert 128 + 9 == 137 and 128 + 11 == 139 and 128 + 15 == 143


def test_migration_locks():
    m, page = program("migration-risk-check", "migration_check"), PAGES["migration-locks"]

    def kinds(sql):
        out = []
        for _, s in m.statements(sql):
            out += [kind for kind, rx, *_ in m.RULES if re.search(rx, s, re.I) and not (kind == "FAIL" and re.search(r"\bDEFAULT\b", s, re.I))]
        return out
    parts = re.split(r"^## ", book("migration-locks", "statements"), flags=re.M)[1:]
    for part in parts:
        kind = part.split(":")[0].split("\n")[0]
        for row in rows(part):
            assert kinds(marked(row[0])[0] + ";") == ([] if kind == "Fine" else [kind]), row
    recipes = re.findall(r"```sql\n(.*?)```", page, re.S)
    assert len(recipes) == 4 and all(kinds(x) == [] for x in recipes[:3])
    assert kinds(recipes[3]) == ["FAIL", "LOCK", "APP"]


def test_api_changes():
    m, page = program("openapi-breaking-changes", "openapi_diff"), PAGES["api-changes"]

    def verdict(old, new, sent, need=((), ())):
        """What the program says when the field x changes. None means that there is no such field."""
        def doc(x, required):
            shape = {"type": "object", "properties": {"id": {"type": "string"}, **({"x": x} if x else {})}, "required": list(required)}
            body = {"content": {"application/json": {"schema": shape}}}
            return {"paths": {"/a": {"post": {**({"requestBody": body} if sent else {}), "responses": {"200": {"description": "", **({} if sent else body)}}}}}}
        d = m.Diff(doc(old, need[0]), doc(new, need[1]))
        d.run()
        return "breaks" if d.breaks else "risk" if d.risks else "fine"
    text, whole, some = {"type": "string"}, {"type": "integer"}, {"type": "number"}
    few, more = {"type": "string", "enum": ["a", "b"]}, {"type": "string", "enum": ["a", "b", "c"]}
    cases = {"a field is gone": (text, None), "a new optional field": (None, text), "a new required field": (None, text, ((), "x")), "optional becomes required": (text, text, ((), "x")),
             "required becomes optional": (text, text, ("x", ())), "whole numbers become any numbers": (whole, some), "any numbers become whole numbers": (some, whole),
             "a number becomes text, or text a number": (some, text), "it can now be empty (`null`)": (text, {"type": ["string", "null"]}), "it can no longer be empty (`null`)": ({"type": ["string", "null"]}, text),
             "one more value in a fixed list": (few, more), "one value less in a fixed list": (more, few), "a stricter limit, such as a shorter text": ({**text, "maxLength": 9}, {**text, "maxLength": 5}),
             "a wider limit": ({**text, "maxLength": 5}, {**text, "maxLength": 9}), "another format, such as a date with a time": ({**text, "format": "date"}, {**text, "format": "date-time"})}
    fields, addresses = all_tables(page)
    assert [r[0] for r in fields] == list(cases)
    for name, sends, receives in fields:
        old, new, *need = cases[name]
        for sent, told in ((True, sends), (False, receives)):
            assert re.match(r"\w+", told)[0] == verdict(old, new, sent, *need), (name, sent)

    def whole_api(**new):
        get = {"parameters": [{"in": "query", "name": "q", "schema": text}], "responses": {"200": {"content": {"application/json": {"schema": text}, "application/xml": {"schema": text}}}}}
        d = m.Diff({"paths": {"/a": {"get": get}}}, {"paths": new["paths"] if "paths" in new else {"/a": {"get": {**get, **new}}}})
        d.run()
        return "breaks" if d.breaks else "risk" if d.risks else "fine"
    q, body = {"in": "query", "name": "q", "schema": text}, {"application/json": {"schema": text}, "application/xml": {"schema": text}}
    same = {"parameters": [q], "responses": {"200": {"content": body}}}
    checks = [whole_api(paths={}), whole_api(paths={"/a": {"get": same}, "/b": {"get": same}}), whole_api(parameters=[q, {**q, "name": "r"}]), whole_api(parameters=[q, {**q, "name": "r", "required": True}]),
              whole_api(parameters=[]), whole_api(security=[{"key": []}]), whole_api(responses={"201": {"content": body}}), whole_api(responses={"200": {"content": {"application/json": body["application/json"]}}}), whole_api(deprecated=True)]
    assert [re.match(r"\w+", r[1])[0] for r in addresses] == checks
    order = lambda fields, required: {"paths": {"/a": {"get": {"responses": {"200": {"content": {"application/json": {"schema": {"type": "object", "properties": fields, "required": required}}}}}}}}}
    d = m.Diff(order({"id": whole, "total": whole, "status": few, "note": text}, ["note"]), order({"id": text, "total": whole, "status": more, "note": text, "currency": text}, []))
    d.run()
    assert len(d.breaks) == 2 and len(d.risks) == 1 and "Two changes break apps, one is a risk, one is fine, and one question is open." in page


def test_regex_review():
    m, page = program("regex-tester", "regex_test"), PAGES["regex-review"]

    def hangs(pattern, seeds):
        try:
            out = subprocess.run([sys.executable, "-c", m.PROBE], input=json.dumps([pattern, 0, seeds]), capture_output=True, text=True, timeout=12).stdout.split()
        except subprocess.TimeoutExpired:
            return True
        return out[-1] == "SLOW"
    shapes = re.findall(r"^- `([^`]+)` hangs on .*?Write `([^`]+)`", page, re.M)
    assert len(shapes) == 5
    r = random.Random(3)
    for bad, good in shapes:
        seeds = ["aaaa", "1111", ",,,,", "word"]
        assert hangs(bad, seeds) and not hangs(good, seeds), bad
        for _ in range(3000):
            text = "".join(r.choice("aab1, ") for _ in range(r.randrange(8)))
            assert bool(re.search(bad, text)) == bool(re.search(good, text)), (bad, good, text)
    found = re.findall(r"^- \*\*([^*]+)\*\*.*?: `([^`]+)`\. Yes: (.*?)\. No: (.*?)\.$", section(page, "Checked patterns").replace("`,\n  `", "`, `"), re.M)
    assert len(found) == 9
    for name, pattern, yes, no in found:
        assert all(re.search(pattern, x) for x in marked(yes)) and not any(re.search(pattern, x) for x in marked(no)), name
        assert not hangs(pattern, marked(yes)), name
    assert re.search(r"\d{3}-\d{4}", "9123-45678") and all(bool(re.search(r"^[0-9]{3}-[0-9]{4}$", x)) == ok for x, ok in (("123-4567", True), ("9123-45678", False), ("123-456", False), ("123 4567", False)))


# --- shop


def money(text):
    from decimal import Decimal
    return Decimal(text.replace(",", ""))


def test_break_even(run):
    page = PAGES["break-even"]
    out = run("break-even-planner/break_even.py", "--price", "25", "--cost", "14", "--fixed", "1200", "--target", "500", "--discount", "10", ok=0)[1]
    assert "margin           44.0%" in out and "to cover the costs: 110 units, 2,750.00 in sales, 5 a day" in out and "to also earn 500.00: 155 units, 3,875.00 in sales, 6 a day" in out
    assert "the price is 22.50" in out and "sales must grow by 29%" in out
    assert "125 units" in run("break-even-planner/break_even.py", "--price", "25", "--cost", "15.40", "--fixed", "1200", ok=0)[1] and "125 a month, still 5 a day" in page
    more, fewer, markup = all_tables(book("break-even", "discounts"))
    head = lambda title: [int(x) for x in re.findall(r"(\d+)% (?:off|up)", re.search(rf"## {title}.*?\n(\| Margin.*?)\n", book("break-even", "discounts"), re.S)[1])]
    for m, *cells in more:
        for d, told in zip(head("More sales"), cells):
            left, new = int(m[:-1]), int(m[:-1]) - d
            assert told == "never" if new <= 0 else abs(float(told.split("%")[0]) - (left / new - 1) * 100) <= 0.5, (m, d)
    for m, *cells in fewer:
        for d, told in zip(head("Sales that may be lost"), cells):
            assert abs(float(told[:-1]) - (1 - int(m[:-1]) / (int(m[:-1]) + d)) * 100) <= 0.5, (m, d)
    for k, m in markup:
        cost, price = 100, 100 + int(k[:-1])
        assert abs(float(m[:-1]) - (price - cost) / price * 100) <= 0.05, k


def test_invoice_writing(run):
    page = PAGES["invoice-writing"]
    lines = "description,qty,unit_price,discount,line_total\n" + "".join(",".join((d.replace(",", ""), q, p, off, a)) + "\n" for d, q, p, off, a in all_tables(page)[0])
    out = run("invoice-math-check/invoice_check.py", "a.csv", "--tax", "19", "--subtotal", "471.90", "--tax-amount", "89.66", "--total", "561.56", ok=0, files={"a.csv": lines})[1]
    assert "Subtotal: 324.00 + 102.00 + 45.90 = 471.90" in page and "Total: 561.56" in page and "total      561.56" in out
    m = program("invoice-maker", "make_invoice")
    tables, text = load(ROOT / "make_text_tables.py"), book("invoice-writing", "words")
    for part in re.split(r"^## ", text, flags=re.M)[1:]:
        keys = [k for name in re.search(r"^\| Language \| (.*) \|$", part, re.M)[1].split(" | ") for k, v in m.WORDS["en"].items() if v == name]
        table = {r[0]: r[1:] for r in rows(part)}
        assert len(table) == 34 and all(table[tables.LANGUAGES[c]] == [m.WORDS[c][k].replace("\u200c", " ") for k in keys] for c in m.WORDS if c != "en")


def test_invoice_sums(run):
    page = PAGES["invoice-sums"]
    lines = "description,qty,unit_price,line_total\n" + "".join(",".join(r) + "\n" for r in all_tables(page)[1])
    out = run("invoice-math-check/invoice_check.py", "a.csv", "--tax", "20", "--subtotal", "464.60", "--tax-amount", "92.92", "--total", "575.52", ok=1, files={"a.csv": lines})[1]
    assert "557.52" in out and "18.00 difference; two digits may be swapped" in out and 1800 % 9 == 0
    for price, at_end, per_line in (("1.05", "0.60", "0.60"), ("1.03", "0.59", "0.60")):
        out = run("invoice-math-check/invoice_check.py", "b.csv", "--tax", "19", ok=0, files={"b.csv": "description,qty,unit_price\n" + f"a,1,{price}\n" * 3})[1]
        assert f"tax        {at_end}" in out and ("when rounded" in out) == (at_end != per_line) and at_end in page


def test_price_changes(run):
    page = PAGES["price-changes"]
    back, cash, example = all_tables(page)
    for off, up in back:
        d = float(off[:-1])
        assert abs(float(up[:-1]) - (100 / (100 - d) - 1) * 100) < 0.05
    files = {"p.csv": "product,price\n" + "".join(f"p{i},{r[0]}\n" for i, r in enumerate(example))}
    for option, column in ((("--round", "0.05"), 2), (("--ending", "0.99"), 3)):
        run("price-list-updater/update_prices.py", "p.csv", "--change", "+8%", *option, "-o", "n.csv", ok=0, files=files)
        new = [x.split(",") for x in (run.dir / "n.csv").read_text(encoding="utf-8-sig").splitlines()[1:]]
        assert [r[1] for r in new] == [r[column] for r in example], option
        (run.dir / "n.csv").unlink()
    for r in example:
        assert abs(float(r[0]) * 1.08 - float(r[1])) < 1e-9
        assert abs(round(float(r[1]) / 0.05) * 0.05 - float(r[2])) < 1e-9
    core = pytest.importorskip("babel.core")
    fractions = core.get_global("currency_fractions")
    smallest = {c: ((v[3] or 1) / 10 ** v[2]) for c, v in fractions.items()}
    assert [float(r[1]) for r in cash] == [smallest["CHF"], smallest["DKK"], smallest["SEK"], smallest["HUF"]]
    assert smallest["CAD"] == 0.05 and smallest["NOK"] == smallest["CZK"] == 1
    assert all(fractions[c][0] == 0 for c in ("JPY", "KRW", "VND", "CLP", "IDR")) and all(fractions[c][0] == 3 for c in ("KWD", "BHD", "JOD", "LYD", "TND", "OMR"))


def test_when_to_reorder():
    from math import ceil, sqrt
    from statistics import NormalDist, mean, pstdev
    page = PAGES["when-to-reorder"]
    service, roots = all_tables(page)
    for times, z in service:
        assert round(NormalDist().inv_cdf(int(re.match(r"\d+", times)[0]) / 100), 2) == float(z), times
    weeks = re.search(r"^\| Delivery in weeks \| (.*) \|$", page, re.M)[1].split(" | ")
    assert [f"{sqrt(int(w)):.2f}" for w in weeks] == roots[0][1:]
    sales = [int(x) for x in re.search(r"Sales of eight weeks: ([\d, ]+)", page)[1].split(",")]
    spread, average = pstdev(sales), mean(sales)
    reserve = ceil(1.64 * round(spread, 2) * 1.41)
    assert (average, sum((x - average) ** 2 for x in sales), round(spread, 2), reserve) == (21, 56, 2.65, 7) == (21, 56, 2.65, ceil(NormalDist().inv_cdf(0.95) * spread * sqrt(2)))
    assert average * 2 + reserve == 49 and average * (2 + 4) + reserve - 55 == 78 and (55 - 49) / 3 == 2 and "**49**" in page and "**78**" in page


def test_shift_rota():
    page = PAGES["shift-rota"]
    plan, count = all_tables(page)
    shifts = {name: [set(x.split(", ")) for x in days] for name, *days in plan}
    assert all(len(d) == 1 for d in shifts["Early"]) and all(len(d) == 2 for d in shifts["Late"])
    most = {"Ana": 5, "Ben": 5, "Chen": 5, "Dara": 4}
    for name, total, late, saturday in count:
        row = "".join("E" if name in e else "L" if name in x else "-" for e, x in zip(shifts["Early"], shifts["Late"]))
        assert not any(name in e and name in x for e, x in zip(shifts["Early"], shifts["Late"])) and "LE" not in row
        assert (6 - row.count("-"), row.count("L"), row[5] != "-") == (int(total), int(late), saturday == "yes") and int(total) <= most[name]
        assert max(map(len, row.split("-"))) <= 5
    assert "Chen" not in shifts["Late"][1] | shifts["Early"][1] and not any("Dara" in e for e in shifts["Early"]) and sum(most.values()) == 19


def test_text_message_length():
    m, page = program("sms-length-check", "sms_length"), PAGES["text-message-length"]
    for n, plain, other in rows(page):
        for size, sign in ((int(plain.split()[-1]), "a"), (int(other.split()[-1]), "я")):
            assert m.parts(sign * size)[2] == int(n) and m.parts(sign * (size + 1))[2] == int(n) + 1
    text = re.search(r"^> (.*)$", page, re.M)[1]
    dash = text.replace("–", "-").replace("’", "'")
    assert m.parts(text)[:3] == m.parts(dash)[:3] == ("unicode", 101, 2) and m.parts(dash.replace("ë", "e"))[:3] == ("plain", 101, 1)
    assert m.parts("Hello, your order 4711 is ready")[0] == "plain" and 2000 * 0.05 * 2 == 200
    file = book("text-message-length", "alphabet")
    line = lambda start: re.search(rf"^- {start}: (.*)$", file, re.M)[1]
    listed = set(line("Marks").split(", the space")[0].replace(" ", "") + line("Letters with accents").replace(" ", "") + line("Greek capitals").split(".")[0].replace(" ", ""))
    assert listed == {c for c in m.GSM if not (c.isascii() and c.isalnum()) and c not in " \n\r"} and set(line("Counted twice").split()) == m.TWICE - {"\f"} == set(re.search(r"The signs `([^`]+)` count twice", page)[1].split())
    outside = re.search(r"^Not in it.*?: (.*), and all emoji", file, re.M)[1]
    assert not set(outside.replace(",", "").replace(" ", "")) & (m.GSM | m.TWICE)
    for sign, write in rows(file.split("## Replacements")[1].split("## Letters")[0]) + rows(file.split("## Letters")[1]):
        for c in sign.split() if len(sign.split()[0]) == 1 else []:
            assert m.swap(c) == write, c


def test_letters_from_a_list():
    page = PAGES["letters-from-a-list"]
    greetings, people = all_tables(page)
    assert len(greetings) == 16 == int(re.search(r"greetings in (\d+) languages", page)[1])
    assert all(len(r) == 4 and all(r) for r in greetings)
    plain = lambda x: __import__("unicodedata").normalize("NFD", x.lower()).encode("ascii", "ignore")
    assert plain(people[0][0]) == plain(people[2][0]) and people[1][1] == ""


# --- home


def test_calendar_files():
    from datetime import date
    page = PAGES["calendar-files"]
    months = "January February March April May June July August September October November December".split()
    days = "MO TU WE TH FR SA SU".split()

    def dates(line, first, count):
        """The dates of a rule: only the parts that the page uses."""
        part = dict(x.split("=") for x in line.split(":")[1].split(";"))
        step, by, out, d = int(part.get("INTERVAL", 1)), part.get("BYDAY", "").split(",") if "BYDAY" in part else [], [], first
        while len(out) < count:
            week = ((d - timedelta(d.weekday())) - (first - timedelta(first.weekday()))).days // 7
            if part["FREQ"] == "WEEKLY":
                fits = week % step == 0 and (days[d.weekday()] in by if by else d.weekday() == first.weekday())
            elif part["FREQ"] == "MONTHLY" and by:
                fits = days[d.weekday()] == by[0][-2:] and (d.day - 1) // 7 + 1 == int(by[0][:-2])
            elif part["FREQ"] == "MONTHLY":
                fits = (d + timedelta(1)).day == 1 if part.get("BYMONTHDAY") == "-1" else d.day == first.day
            else:
                fits = part["FREQ"] == "DAILY" or (d.month, d.day) == (first.month, first.day)
            out += [d] * fits
            d += timedelta(1)
        return out
    for _, line, told in rows(page):
        want, open_days = [], []
        for number, month in re.findall(r"(\d+)(?: (January|February|March|April)\b)?", told.split(" of ")[0]):
            open_days.append(int(number))
            if month:
                want += [date(2027, months.index(month) + 1, n) for n in open_days]
                open_days = []
        if " of " in told:
            want = [date(int(y), 1, 5) for y in re.findall(r"20\d\d", told)]
        assert dates(marked(line)[0], date(2027, 1, 5), 4) == want, line
    assert dates("RRULE:FREQ=MONTHLY;BYMONTHDAY=-1", date(2027, 1, 31), 3) == [date(2027, 1, 31), date(2027, 2, 28), date(2027, 3, 31)]
    text = re.search(r"```\n(BEGIN:VCALENDAR.*?)```", page, re.S)[1]
    lines, stack = text.strip().split("\n"), []
    for x in lines:
        assert len(x.encode()) <= 75 and re.match(r"[A-Z-]+[:;]", x), x
        name, _, value = x.partition(":")
        if name == "BEGIN":
            stack.append(value)
        elif name == "END":
            assert stack.pop() == value
    events = [dict(re.split(r"[:;]", x, maxsplit=1) for x in part.split("\n") if x and not x.startswith("BEGIN")) for part in text.split("BEGIN:VEVENT")[1:]]
    assert not stack and len({e["UID"] for e in events}) == 2 and all("DTSTAMP" in e for e in events)
    first = datetime.strptime(events[0]["DTSTART"], "%Y%m%dT%H%M%S")
    lessons = dates("RRULE:" + events[0]["RRULE"].split(";COUNT")[0], first.date(), 11)
    off = datetime.strptime(events[0]["EXDATE"], "%Y%m%dT%H%M%S")
    assert first.weekday() == 1 and off.time() == first.time() and off.date() in lessons and events[0]["RRULE"].endswith("COUNT=11") and lessons[-1] == date(2027, 6, 15) and date(2027, 7, 16).weekday() == 4
    assert events[0]["DTEND"] == "20270406T200000" and events[1]["DTEND"].endswith("20270717")


def test_loan_costs(run):
    page, m = PAGES["loan-costs"], program("loan-planner", "loan")
    pay, flat = all_tables(book("loan-costs", "payments"))
    rates = [m.Decimal(x) for x in re.findall(r"(\d+)% \|", re.search(r"^\| Years.*$", book("loan-costs", "payments"), re.M)[0])]
    for years, *cells in pay:
        for rate, told in zip(rates, cells):
            i, n = float(rate) / 1200, int(years) * 12
            assert abs(1000 * i / (1 - (1 + i) ** -n) - float(told)) < 0.00051, (years, rate)
    months = [int(x) for x in re.findall(r"(\d+) months", re.search(r"^\| Flat rate.*$", book("loan-costs", "payments"), re.M)[0])]
    for rate, *cells in flat:
        for n, told in zip(months, cells):
            i, each = float(told[:-1]) / 1200, (1000 + 1000 * float(rate[:-1]) / 100 * n / 12) / n
            assert abs(each * (1 - (1 + i) ** -n) / i - 1000) < 0.25, (rate, n)  # the table has two places
    of = {r[0]: r[1:] for r in pay}
    assert of["3"][rates.index(8)] == "31.336" and "10 × 31.336 = 313.36" in page and of["5"][rates.index(8)] == "20.276" and "202.76" in page
    three, five = (run("loan-planner/loan.py", "--amount", "10000", "--rate", "8", "--months", str(n), ok=0)[1] for n in (36, 60))
    assert "313.36" in three and "1,281.13" in three and "12,165.92" in five and round(12165.92 - 11281.13) == 885
    assert "327.78" in run("loan-planner/loan.py", "--amount", "10000", "--rate", "6", "--months", "36", "--flat", ok=0)[1] and dict((r[0], r[3]) for r in flat)["6%"] == "11.08%" and "11.08% for 6% flat" in page


def test_redact_private_data():
    m, page = program("private-data-redactor", "redact"), PAGES["redact-private-data"]
    before, after = re.findall(r"^> (.*)$", page, re.M)
    text = after
    for label, value in (("[NAME_2]", "Omar Haddad"), ("[NUMBER_1]", "4711")):
        text = text.replace(label, value)
    assert text.replace("Dear Ms [NAME_1]", "Dear Ms Silva").replace("[NAME_1]", "Maria Silva") == before
    assert "Silva" not in after and "Omar" not in after and "4711" not in after
    labels = {x for row in all_tables(page)[0] for x in re.findall(r"\[([A-Z]+)_1\]", row[2])}
    assert {"NAME", "EMAIL", "PHONE", "IBAN", "DATE", "NUMBER"} <= labels
    out = m.redact("Call +49 30 1234567 or write to a@b.example", [], False)
    assert "+49" not in str(out[0]) and "a@b" not in str(out[0])


def test_hidden_subscriptions(run):
    page, m = PAGES["hidden-subscriptions"], program("recurring-charges-finder", "recurring")
    gaps = rows(page.replace("\n   |", "\n|").split("## Example")[0])
    assert [(int(r[0].split(" to ")[0]), int(r[0].split(" to ")[1]), int(r[2])) for r in gaps] == [(lo, hi, year) for _, lo, hi, year, _ in m.CADENCE]
    lines, found = all_tables(page.split("## Example")[1])
    out = run("recurring-charges-finder/recurring.py", "s.csv", ok=0, files={"s.csv": "date,text,amount\n" + "".join(f"{d},{t},-{a}\n" for d, t, a in lines)})[1]
    assert "Still running: 550.56 a year" in out and "12 charges read, 3 repeat" in out and "rose from 10.99" in out
    for name, how, last, year in found:
        assert f"{name.lower()} | {how} | {last} | {year} |" in out
    shop = [datetime.strptime(d, "%Y-%m-%d") for d, t, _ in lines if "SUPERMARKET" in t]
    assert [(b - a).days for a, b in zip(shop, shop[1:])] == [36, 28]


def test_who_owes_whom(run):
    page = PAGES["who-owes-whom"]
    costs, balance = all_tables(page)
    out = run("shared-expenses-settler/settle.py", "e.csv", ok=0, files={"e.csv": "paid_by,amount,for,note\n" + "".join(f"{a},{b},{'' if c == 'all' else c.replace(', ', ';')},{d}\n" for a, b, c, d in costs)})[1]
    for x in re.findall(r"^- (\w+ pays \w+ [\d.]+)$", page, re.M):
        assert x in out
    assert out.count(" pays ") == 3 and all(" | ".join(r) in out for r in balance) and sum(money(r[3]) for r in balance) == 0


def test_where_money_goes():
    lines, groups = all_tables(PAGES["where-money-goes"].split("## Example")[1])
    total = sum(money(r[2]) for r in lines)
    assert len(lines) == 9 and total == money("1062.45")
    spent = money(groups[-1][1])
    assert sum(money(r[1]) for r in groups[:-1]) == spent == money("1137.55") and money("2400") - spent - 200 == total
    assert all(round(money(r[1]) / spent * 100) == int(r[2][:-1]) for r in groups) and sum(int(r[2][:-1]) for r in groups[:-1]) == 100
    assert money("86.40") + money("92.15") == money(groups[1][1])


# --- desk


def test_split_test(run):
    from math import sqrt
    m, page = program("ab-test-judge", "ab_test"), PAGES["split-test"]

    def by_hand(k1, n1, k2, n2):
        """Steps 3 to 6 of the page: rates in percent, spreads, and the two ends."""
        a, b = round(k1 / n1 * 100, 2), round(k2 / n2 * 100, 2)
        spread = a * (100 - a) / n1 + b * (100 - b) / n2
        return b - a - 1.96 * sqrt(spread), b - a + 1.96 * sqrt(spread)
    verdict = lambda low, high: "B" if low > 0 else "A" if high < 0 else "-"
    for figures, ends, told in (((120, 2400, 156, 2380), (0.23, 2.87), "From 1.55 - 1.32 = 0.23 to 1.55 + 1.32 = 2.87."), ((48, 1000, 57, 1010), (-1.10, 2.78), "From -1.10 to 2.78.")):
        found = by_hand(*figures)
        assert told in page and all(abs(x - y) <= 0.006 for x, y in zip(found, ends)), found
        assert verdict(*found) == verdict(*m.difference(*figures, 95))
    r, same, tries = random.Random(5), 0, 4000
    for _ in range(tries):
        n1, n2 = r.randrange(300, 9000), r.randrange(300, 9000)
        k1, k2 = (max(10, round(n * r.uniform(0.02, 0.3))) for n in (n1, n2))
        ours, exact = verdict(*by_hand(k1, n1, k2, n2)), verdict(*m.difference(k1, n1, k2, n2, 95))
        assert {ours, exact} != {"A", "B"}
        same += ours == exact
    assert same / tries > 0.99
    rises = (10, 20, 30, 50, 100)
    for today, *cells in rows(book("split-test", "visitors")):
        for rise, told in zip(rises, cells):
            p, q = float(today[:-1]), float(today[:-1]) * (1 + rise / 100)
            simple = 16 * (p + q) / 2 * (100 - (p + q) / 2) / (q - p) ** 2
            assert 0.93 < simple / float(money(told)) < 1.13, (today, rise)
    assert abs(2400 - 2380) < 3 * sqrt(2400 + 2380) and "about 8,200 visitors" in page and m.sample(0.05, 0.06, 80, 95) == 8158


def test_cv_and_job_ad():
    page = PAGES["cv-and-job-ad"]
    line = re.findall(r"^> (.*)$", page, re.M)[-1]
    answers = re.search(r'After the answers "(.*?)":', page, re.S)[1]
    assert "Lightspeed" in answers and "800" in answers and "B1" in answers and all(x in line for x in ("Lightspeed", "800", "B1", "two new colleagues"))
    assert "team lead" not in line.lower() and len(all_tables(page)[0]) == 4


def test_weigh_options(run):
    page = PAGES["weigh-options"]
    given, scores = all_tables(page)
    kind = {"less": "low", "more": "high", "score": ""}
    lines = "criterion,weight,better,Old Town,Harbor,Hillside\n" + "".join(f"\"{c}\",{w},{kind[b]},{','.join(x.replace(',', '') for x in v)}\n" for c, w, b, *v in given)
    out = run("decision-matrix/decide.py", "m.csv", ok=0, files={"m.csv": lines})[1]
    result = dict(re.findall(r"\d\. ([\w ]+): ([\d.]+) of 10", out))
    assert [f"{float(result[o]):.1f}" for o in ("Old Town", "Harbor", "Hillside")] == scores[-1][2:]
    points = {}
    for name, weight, better, *values in given:
        v = [float(x.replace(",", "")) for x in values]
        points[name.split(",")[0]] = v if better == "score" else [10 * ((x - min(v)) if better == "more" else (max(v) - x)) / (max(v) - min(v)) for x in v]
    for name, weight, *cells in scores[:-1]:
        assert [f"{x:.1f}" for x in points[name]] == cells, name
    weights = {r[0].split(",")[0]: int(r[1]) for r in given}
    assert sum(weights.values()) == int(scores[-1][1]) == 23

    def first(changed):
        w = {**weights, **changed}
        total = [sum(w[c] * points[c][i] for c in w) for i in range(3)]
        return ("Old Town", "Harbor", "Hillside")[total.index(max(total))]
    assert first({}) == first({"Minutes to work": 10}) == "Hillside" and first({"Minutes to work": 11}) == "Old Town"
    assert (8 * 10 + 6 * 0 + 5 * 10 + 4 * 9, round(166 / 23, 1)) == (166, 7.2)


def test_work_hours(run):
    page = PAGES["work-hours"]
    decimal, shifts = re.search(r"^\| Minutes \|(.*)\|\n.*\n\| Decimal \|(.*)\|$", page, re.M), all_tables(page)[-1]
    assert all(f"{int(m) / 60:.2f}" == d.strip() for m, d in zip(decimal[1].split("|"), decimal[2].split("|")))
    lines, total = "date,start,end,break\n", 0
    for day, start, end, pause, minutes, hours in shifts:
        number = re.search(r"(\d+) Jan", day)[1]
        lines += f"2027-01-{int(number):02},{start},{end},{pause}\n"
        sums, told = minutes.split(" = ")
        parts = [int(x.replace(",", "")) for x in re.findall(r"[\d,]+", sums)]
        signs = [1] + [1 if s == "+" else -1 for s in re.findall(r"[+-]", sums)]
        assert sum(s * x for s, x in zip(signs, parts)) == int(told) and f"{int(told) // 60}:{int(told) % 60:02}" == hours, day
        total += int(told)
    out = run("timesheet-calculator/hours.py", "h.csv", "--pay", "15.50", "--overtime-day", "8", ok=0, files={"h.csv": lines})[1]
    assert total == 1940 and "32:20 (32.33)" in out and "0:35" in out and round(1940 / 60 * 15.5, 2) == 501.17 and "501.17" in out
    assert re.findall(r"\((\d+\.\d\d)\)", out)[:4] == ["8.00", "8.25", "7.75", "8.33"]
    assert (7.75 - 7.45) * 60 == pytest.approx(18) and "eighteen minutes" in page


def test_working_days(run):
    import calendar
    from datetime import date
    page = PAGES["working-days"]
    for name, normal, leap in rows(page):
        month = list(calendar.month_name).index(name)
        assert [int(normal), int(leap)] == [date(y, month, 1).timetuple().tm_yday - 1 for y in (2027, 2028)], name
    assert [y for y in range(2026, 2030) if calendar.isleap(y)] == [2028]
    for day, month, year, weekday in re.findall(r"(\d+) (January) (\d{4}) is a (\w+day)", page):
        assert f"{date(int(year), 1, int(day)):%A}" == weekday
    out = run("workday-calculator/workdays.py", "between", "2027-01-04", "2027-02-01", "--holidays", "2027-01-06", ok=0)[1]
    assert "20 working days" in out and "19 if the first day is not counted" in out and "28 calendar days" in out
    assert date(2027, 1, 6).weekday() == 2 and 4 * 5 + 1 - 1 == 20 and (31 + 1) - 4 == 28
    assert "Tuesday 2027-01-19" in run("workday-calculator/workdays.py", "add", "2027-01-04", "10", "--holidays", "2027-01-06", ok=0)[1]
    counted = [int(x) for x in re.findall(r"\d+", re.search(r"Ten working days after 4 January 2027: (.*?)\. The", page, re.S)[1])]
    assert counted == [d for d in range(5, 20) if date(2027, 1, d).weekday() < 5 and d != 6] and len(counted) == 10
    babel = pytest.importorskip("babel")
    names, known = babel.Locale("en").territories, set()
    from babel.localedata import locale_identifiers
    for x in locale_identifiers():
        place = babel.Locale.parse(x)
        if place.territory and (place.weekend_start, place.weekend_end) == (4, 5):
            known.add(names[place.territory])
    listed = set(re.split(r", | and ", re.sub(r"\s+", " ", re.search(r"Friday and Saturday are free in (.*?)\. In the", page, re.S)[1])))
    assert listed == known | {"Bangladesh"}  # the table of Babel has no weekend for Bangladesh; it has been Friday and Saturday since 2005


def test_reference_check(run):
    page = PAGES["reference-check"]
    example = page.split("## Example\n")[1]
    text = re.search(r"^> (.*)$", example, re.M)[1]
    entries = re.findall(r"^- (\w+, [A-Z]\..*\(\d{4}\).*)$", example, re.M)
    out = run("citation-checker/check_citations.py", "p.md", files={"p.md": f"{text}\n\n## References\n\n" + "\n".join(entries) + "\n"})[1]
    assert "5 different citations in the text, 4 entries in the list" in out and "Five citations, four entries, three findings." in page
    assert "cited, not in the list: Lind & Berg, 2012" in out and "cited, not in the list: Moreau, 2018" in out and out.count("never cited: Tanaka") == 1
    weigh = lambda digits, weights: sum((10 if d == "X" else int(d)) * w for d, w in zip(digits, weights))
    ten, thirteen = lambda x: weigh(x, range(10, 0, -1)) % 11 == 0, lambda x: weigh(x, [1, 3] * 7) % 10 == 0
    assert thirteen("9780306406157") and not thirteen("9780306406158") and ten("0306406152") and ten("080442957X") and not ten("0306406125")
    assert weigh("03785955", range(8, 0, -1)) % 11 == 0 and weigh("2434561X", range(8, 0, -1)) % 11 == 0 and weigh("03785956", range(8, 0, -1)) % 11
    m = program("citation-checker", "check_citations")
    assert hasattr(m, "main")


def test_flash_cards(run):
    page = PAGES["flash-cards"]
    block = re.search(r"```\n(#separator.*?)```", page, re.S)[1]
    cards = [x.split("\t") for x in block.strip().split("\n")[4:]]
    assert all(len(c) == 3 for c in cards)
    run("flashcard-builder/make_cards.py", "c.txt", "-o", "d.txt", ok=0, files={"c.txt": "".join(" | ".join(c) + "\n" for c in cards)})
    assert (run.dir / "d.txt").read_text(encoding="utf-8") == block
    faults, notes = all_tables(page)
    assert len(faults) == 6 and all(len(a.split()) <= 15 for _, a in notes)


def test_sample_size():
    from math import comb
    page, m = PAGES["sample-size"], program("pilot-size-planner", "pilot_size")
    need, proven, survey = all_tables(book("sample-size", "tables"))

    def luck(good, people, rate):
        """The chance of so many good results or more, straight from the definition."""
        return sum(comb(people, i) * rate ** i * (1 - rate) ** (people - i) for i in range(good, people + 1))
    for rate, *cells in need:
        for bad, told in enumerate(cells):
            n, r = int(money(told)), int(rate[:-1]) / 100
            assert luck(n - bad, n, r) <= 0.05 < luck(n - 1 - bad, n - 1, r), (rate, bad)
    for people, *cells in proven:
        for bad, told in enumerate(cells):
            n, r = int(people), int(told[:-1]) / 100
            assert luck(n - bad, n, r) <= 0.05 < luck(n - bad, n, r + 0.01), (people, bad)
    for answers, *cells in survey:
        for share, told in zip((50, 20, 10), cells):
            assert abs(1.96 * (share * (100 - share) / int(money(answers))) ** 0.5 - float(told)) <= 0.051
    of = {r[0]: r[1:] for r in need}
    assert of["90%"][:3] == ["29", "46", "61"] and dict((r[0], r[1]) for r in proven)["10"] == "74%" and int(m.proven_rate(27, 29) * 100) == 79
    assert dict((r[0], r[1]) for r in survey)["400"] == "4.9" and "± 4.9 points, so between 45% and 55%" in page


def test_quiz_writing(run):
    page = PAGES["quiz-writing"]
    question = re.search(r"^> (Why.*)$", page, re.M)[1]
    options = dict(re.findall(r"^> - ([A-D])\) (.*)$", page, re.M))
    right = re.search(r"^Right: ([A-D])\.", page, re.M)[1]
    assert len(options) == 4 and len(options[right]) < max(map(len, options.values())) and options[right].startswith("It is less dense")
    wrong = [v for k, v in options.items() if k != right]
    out = run("quiz-page-builder/build_quiz.py", "q.csv", "-o", "q.html", ok=0, files={"q.csv": "question,correct,wrong1,wrong2,wrong3,explanation\n" + ",".join([question, options[right], *wrong, "Water expands by 9%"]) + "\n"})[1]
    assert "1 questions written" in out and "warning" not in out


def test_study_calendar():
    from datetime import date
    page = PAGES["study-calendar"]
    topics = dict((n, int(h)) for n, h in re.findall(r"(\w+) (\d)(?: hours)?(?: \(hard\))?[,.]", re.search(r"Sundays off\. (.*)$", page, re.M)[1].replace(" hours (hard)", "")))
    assert topics == {"Genetics": 4, "Cells": 3, "Evolution": 2, "Plants": 2, "Ecology": 2}
    exam, spent, done, reviews, last = date(2027, 2, 15), dict.fromkeys(topics, 0), {}, {}, []
    days = [date(2027, 2, 1) + timedelta(i) for i in range(14) if (date(2027, 2, 1) + timedelta(i)).weekday() != 6]
    table = rows(page)
    assert exam.weekday() == 0 and [r[0] for r in table] == [f"{d:%a} {d.day} Feb" for d in days] and len(days) == 12
    for d, (_, review, new) in zip(days, table):
        reviews[d] = [x for x in review.split(", ") if x]
        minutes = 15 * len(reviews[d])
        for what, h, mi in re.findall(r"([\w ]+?) (\d):(\d\d)", new):
            size = int(h) * 60 + int(mi)
            minutes += size
            if what.strip() == "old papers":
                last.append(d)
                continue
            assert all(spent[t] == topics[t] * 60 for t in list(topics)[:list(topics).index(what.strip())]), "one topic after the other"
            spent[what.strip()] += size
            if spent[what.strip()] == topics[what.strip()] * 60:
                done[what.strip()] = d
        assert minutes <= 120, d
    assert spent == {t: h * 60 for t, h in topics.items()} and last == days[-2:]
    want = {d: [] for d in days}
    for t, d in done.items():
        for later in (1, 3, 7):
            due = next((x for x in days if x >= d + timedelta(later)), None)
            if due and due not in last:
                want[due].append(t)
    assert {d: sorted(x) for d, x in want.items()} == {d: sorted(x) for d, x in reviews.items()}
    assert sum(map(len, want.values())) * 15 == 165 and 13 + 3 + 4 == 20 and len(days) * 2 == 24


def test_words_from_a_text(run):
    page = PAGES["words-from-a-text"]
    text = re.search(r"^> (.*)$", page, re.M)[1]
    forms = {"el horno": "horno", "la panadería": "panadería", "el panadero": "panadero", "la masa": "masa", "funcionar": "funciona", "encender": "enciende", "roto": "roto", "esperar": "espera"}
    table = rows(page)
    assert [r[0] for r in table] == list(forms)
    for word, times, _, sentence in table:
        assert len(re.findall(rf"\b{forms[word]}\b", text, re.I)) == int(times), word
        assert re.search(re.escape(sentence.replace("**", "").rstrip(".")), text, re.I), word
    out = run("vocabulary-miner/mine_words.py", "t.txt", ok=0, files={"t.txt": text})[1]
    assert "horno | 5x" in out and "panadería | 2x" in out


# --- pages


def test_compare_two_lists(run):
    page = PAGES["compare-two-lists"]
    _, old, new = all_tables(page)
    lines = lambda t: "Number,Name,Price,Stock\n" + "".join(",".join(r) + "\n" for r in t)
    out = run("csv-compare/csv_compare.py", "old.csv", "new.csv", files={"old.csv": lines(old), "new.csv": lines(new)})[1]
    first, second = ({r[0]: r for r in t} for t in (old, new))
    changed = [(k, i) for k in first if k in second for i in (1, 2, 3) if (first[k][i] != second[k][i] if i == 1 else money(first[k][i]) != money(second[k][i]))]
    assert (set(second) - set(first), set(first) - set(second)) == ({"A103"}, {"A102"}) and len(changed) == 3 and "1 new, 1 gone, 3 cells changed" in page and len(old) - 1 + 1 == len(new)
    for key, i in changed:
        was, now = first[key][i], second[key][i]
        assert f"{was} → {now}" in page and key in out
    assert "A103" in out and "A102" in out and "24.00" in out and "240.00" in out


def test_broken_tables(run):
    page, text = PAGES["broken-tables"], book("broken-tables", "letters")
    back = lambda x, codec="utf-8": x.encode("cp1252").decode(codec)
    accents, marks, scripts, old = all_tables(text)
    pairs = [p for r in accents + marks for p in ((r[0], r[1]), (r[2], r[3])) if p[0]]
    assert len({p[0] for p in pairs}) == len(pairs) > 80
    for letter, shown in pairs:
        if " and a " in shown:
            raw = letter.encode("utf-8")
            assert raw[0:1].decode("cp1252") == shown[0] and bytes(raw[1:]) in (b"\xa0", b"\xad", b"\x81", b"\x8d", b"\x8f", b"\x90", b"\x9d"), letter
        else:
            assert back(shown) == letter
    for signs, what in scripts:
        for sample, name in (("مرحبا", "Arabic"), ("Привет", "Russian"), ("καλή", "Greek"), ("שלום", "Hebrew"), ("नमस्ते", "Hindi"), ("নমস্কার", "Bengali"), ("สวัสดี", "Thai"), ("ひらがな", "Japanese kana"), ("中文字", "Chinese"), ("한국어", "Korean"), ("ạế", "Vietnamese"), ("😀", "emoji")):
            if what.startswith(name):
                starts = [c.encode("utf-8")[:2 if len(signs.split()[0]) == 2 else 1].decode("cp1252") for c in sample if ord(c) > 127]
                assert all(any(s.startswith(x) or x.startswith(s) for x in signs.split(" with ")[0].split()) for s in starts), name
    codecs = {"54936 (GB18030), also 936 (GB2312)": "gb18030"}
    for _, number, written, shown in old:
        if written:
            assert back(shown, codecs.get(number, "cp" + number.split()[0])) == written, number
    block = re.search(r"```\n(Kunde.*?)```", page, re.S)[1]
    fine = [x.split(";") for x in back(block).strip().split("\n")]
    table = all_tables(page)[-1]
    assert [r[:2] for r in fine[1:]] == [r[:2] for r in table]
    for (_, _, amount, day), (_, _, plain, iso) in zip(fine[1:], table):
        d, m, y = day.split(".")
        assert amount.replace(".", "").replace(",", ".") == plain and f"{y}-{m}-{d}" == iso
    out = run("csv-doctor/csv_doctor.py", "k.csv", "--fix", "n.csv", "--plain-dates", "--plain-numbers", files={"k.csv": back(block)})[1]
    assert "separator ';'" in out
    assert [x.split(",") for x in (run.dir / "n.csv").read_text(encoding="utf-8-sig").strip().split("\n")[1:]] == table


def test_links_in_documents(run):
    m, page = program("doc-link-check", "check_links"), PAGES["links-in-documents"]
    anchors, found = all_tables(page)
    assert len(anchors) == 10
    for heading, anchor in anchors:
        assert m.anchors(marked(heading)[0]) == {marked(anchor)[0][1:]}, heading
    assert m.anchors("## Example\n\n## Example\n\n## Example\n") == {"example", "example-1", "example-2"}
    files = {"docs/Setup.md": "# Setup\n\n## First steps\n\n## What you need\n", "docs/faq.md": "# FAQ\n", "img/logo.png": "x", "README.md": "\n\n".join(marked(r[0])[0] for r in found) + "\n"}
    out = run("doc-link-check/check_links.py", ".", files=files, ok=1)[1]
    assert "docs/setup.md: the name on disk is written Setup.md" in out and "did you mean #what-you-need?" in out and "2 broken; 1 web links" in out
    fixed = files["README.md"].replace("docs/setup.md", "docs/Setup.md").replace("#what-do-you-need", "#what-you-need")
    assert "0 broken" in run("doc-link-check/check_links.py", ".", files={"README.md": fixed}, ok=0)[1]


def test_same_name_other_spelling():
    import unicodedata
    page = PAGES["same-name-other-spelling"]
    two = {"ü": "ue", "ä": "ae", "ö": "oe", "å": "aa", "ø": "oe", "ß": "ss"}
    titles = set("dr prof mr mrs herr frau sra gmbh ltd inc sarl".split())

    def forms(name):
        """Every way to write the name by rule 2, as sorted words."""
        out = {""}
        for c in unicodedata.normalize("NFC", name.lower().replace(".", " ").replace(",", " ")):
            plain = "".join(x for x in unicodedata.normalize("NFD", c) if not unicodedata.combining(x)).replace("ø", "o")
            out = {a + b for a in out for b in {plain, two.get(c, plain)}}
        return {" ".join(sorted(w for w in x.split() if w not in titles)) for x in out}
    same = lambda a, b: bool(forms(a) & forms(b))
    members, lines, verdicts = [t for t in all_tables(page) if len(t) == 5]
    texts = [r[0].replace(" MEMBERSHIP", "") for r in lines]
    for name, found, verdict in verdicts:
        text = found.rsplit(", ", 1)[0]
        assert text in texts
        assert same(name, text) == verdict.startswith("sure"), name
        assert money(found.rsplit(", ", 1)[1]) == money(dict((a.replace(" MEMBERSHIP", ""), b) for a, b in lines)[text])
    assert {r[0] for r in verdicts} == {r[0] for r in members} and same("Silva, Ana", "Ana Silva") and same("Müller, Jörg", "Joerg Mueller") and not same("Joerg Mueller", "J. Müller GmbH")
    nine = lambda x: re.sub(r"\D", "", x)[-9:]
    assert nine("+49 170 1234567") == nine("0170 1234567") == "701234567" and "701234567" in page
    m = program("list-matcher", "match_lists")
    assert m.words("+49 170 1234567") == m.words("0170 1234567") == ["701234567"]
    for name, found, verdict in verdicts:
        likely = m.alike(m.words(name), m.words(found.rsplit(", ", 1)[0]))
        assert likely > 0.85 if verdict.startswith("sure") else likely < 1, name
    for table in all_tables(book("same-name-other-spelling", "names")):
        assert len({r[0] for r in table}) == len(table) and all(len(r) == 2 and all(r) for r in table)


def light(color):
    """The light of a color, straight from the formula of WCAG 2."""
    parts = [int(color.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return sum(k * (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for k, v in zip((0.2126, 0.7152, 0.0722), parts))


def ratio(a, b):
    low, high = sorted((light(a), light(b)))
    return (high + 0.05) / (low + 0.05)


def test_readable_colors():
    page, m = PAGES["readable-colors"], program("color-contrast-fixer", "contrast")
    parts, grays, colors = all_tables(book("readable-colors", "contrast"))
    value = {f"{r[0][0]}{c:x}": float(x) for r in parts for c, x in enumerate(r[1:])}
    assert len(value) == 256 and all(abs(light("#" + k * 3) - v) <= 0.00005001 for k, v in value.items())
    by_table = lambda c: 0.2126 * value[c[1:3]] + 0.7152 * value[c[3:5]] + 0.0722 * value[c[5:7]]
    r = random.Random(11)
    for _ in range(3000):
        a, b = (f"#{r.randrange(1 << 24):06x}" for _ in range(2))
        low, high = sorted((by_table(a), by_table(b)))
        assert abs((high + 0.05) / (low + 0.05) - ratio(a, b)) < 0.021 and abs(ratio(a, b) - m.ratio(m.parse(a), m.parse(b))) < 1e-9
    for g, white, black in grays:
        assert abs(ratio(marked(g)[0], "#ffffff") - float(white)) < 0.0101 and abs(ratio(marked(g)[0], "#000000") - float(black)) < 0.0101
    assert ratio("#767676", "#ffffff") >= 4.5 > ratio("#777777", "#ffffff") and ratio("#949494", "#ffffff") >= 3 > ratio("#959595", "#ffffff")
    for _, c, white, on_white, black, on_black in colors:
        for told, better, back in ((white, on_white, "#ffffff"), (black, on_black, "#000000")):
            c = marked(c)[0] if "`" in c else c
            assert 0 <= ratio(c, back) - float(told) < 0.01 and (ratio(c, back) >= 4.5) == (better == "passes")
            assert better == "passes" or ratio(better, back) >= 4.5
    assert f"{light('#8a8a8a'):.4f}" == "0.2542" and "**3.45**" in page and int(ratio("#8a8a8a", "#ffffff") * 100) == 345
    assert round(0x8a * 0.85) == 0x75 and int(ratio("#757575", "#ffffff") * 100) == 460 and "**4.60**" in page
    assert int(ratio("#ffffff", "#ff8800") * 100) == 239 and int(ratio("#000000", "#ff8800") * 100) == 877 and ratio("#ffffff", "#b56008") >= 4.5 and "8.77" in page


def test_brand_colors():
    import colorsys
    page, text = PAGES["brand-colors"], book("brand-colors", "scales")
    steps, bright, dark = all_tables(text)
    for table, paper in ((bright, "#ffffff"), (dark, "#111418")):
        for name, primary, on_primary, soft, on_soft, link, *told in table:
            real = ratio(primary, on_primary), ratio(on_soft, soft), ratio(link, paper)
            assert min(real) >= 4.5 and all(0 <= a - float(b) < 0.1 for a, b in zip(real, told)), name
    for name, hue, *scale in steps:
        lights = [light(c) for c in scale]
        assert len(scale) == 11 and lights == sorted(lights, reverse=True) and ratio(scale[0], scale[-1]) > 12, name

    def hue(color):
        """The formula of step 2."""
        r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
        big, small = max(r, g, b), min(r, g, b)
        h = 60 * (g - b) / (big - small) if big == r else 60 * (b - r) / (big - small) + 120 if big == g else 60 * (r - g) / (big - small) + 240
        return h + 360 if h < 0 else h
    x = random.Random(2)
    for _ in range(500):
        c = f"#{x.randrange(1 << 24):06x}"
        if len({c[1:3], c[3:5], c[5:7]}) > 1:
            assert abs(hue(c) - colorsys.rgb_to_hls(*(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)))[0] * 360) < 1e-6, c
    near = min(steps, key=lambda r: abs(int(r[1][:-1]) - hue("#0f766e")))
    assert round(hue("#0f766e")) == 175 and near[0] == "teal" and int(ratio("#0f766e", "#ffffff") * 10) == 54
    roles = {r[0]: [marked(c)[0] for c in r[1:]] for r in rows(page)}
    white, night = (next(r for r in t if r[0] == "teal") for t in (bright, dark))
    assert roles["button"] == ["#0f766e", "#" + night[1]] and roles["text on the button"] == ["#ffffff", "#" + night[2]]
    assert roles["soft area, such as a hint"] == ["#" + white[3], "#" + night[3]] and roles["text on the soft area"] == ["#" + white[4], "#" + night[4]] and roles["link"][1] == "#" + night[5]
    for i, paper in enumerate(roles["page"]):
        assert min(ratio(roles["button"][i], roles["text on the button"][i]), ratio(roles["soft area, such as a hint"][i], roles["text on the soft area"][i]), ratio(roles["link"][i], paper)) >= 4.5
    css = re.search(r"```css\n(.*?)```", page, re.S)[1].split("@media")
    for i, part in enumerate(css):
        assert re.findall(r"#[0-9a-f]{6}", part) == [c[i] for c in roles.values()]
    assert ratio("#ffdd00", "#282000") > 7


def test_page_in_search(run):
    page = PAGES["page-in-search"]
    lines = ["<!doctype html>"]
    for what, text in all_tables(page)[0]:
        what, text = what.strip("`"), text.strip("`")
        lines.append({"html": f"<html {text}><head>", "title": f"<title>{text}</title>", "meta charset": f'<meta charset="{text}">'}.get(what, f'<{what} {"href" if what[0] == "l" else "content"}="{text}">'))
    head = "\n".join([*lines, "</head>\n"])
    body = "<body><h1>Pan de masa madre</h1><p>" + "pan " * 120 + '</p><img src="a.jpg" alt="Pan en el horno"></body></html>'
    check = lambda html: run("page-seo-check/seo_check.py", "p.html", files={"p.html": html})
    code, out = check(head + body)
    assert code == 0 and "PROBLEM" not in out and "tip" not in out, out
    title, words = re.search(r"<title>(.*?)</title>", head)[1], re.search(r'name="description" content="(.*?)"', head)[1]
    assert f"The title has {len(title)} letters and the description {len(words)}." in page
    m = program("page-seo-check", "seo_check")
    assert "15 to 65 letters" in page and "50 to 165 letters" in page and m.width("日本") == 4
    broken = {"<title>": "there is no title", 'name="description"': "no meta description", 'lang="es"': "does not name its language", 'name="viewport"': "no viewport", '"og:image"': "og:image", 'rel="canonical"': "no canonical"}
    for part, said in broken.items():
        less = head.replace(' lang="es"', "") if part == 'lang="es"' else "\n".join(x for x in head.split("\n") if part not in x)
        assert said in check(less + body)[1], part
    assert "noindex" in check(head.replace("</head>", '<meta name="robots" content="noindex"></head>') + body)[1]
    assert 'no dir="rtl"' in check(head.replace('lang="es"', 'lang="ar"') + body)[1]
    assert re.findall(r'hreflang="([\w-]+)"', head) == ["es", "en", "x-default"]


def test_video_file_size(monkeypatch, capsys):
    page, m = PAGES["video-file-size"], program("video-size-planner", "video_size")
    fits, rate, need = all_tables(book("video-file-size", "sizes"))
    limits = re.search(r"^\| Length \| (.*) \|$", book("video-file-size", "sizes"), re.M)[1].split(" | ")

    def plan(length, limit, sound="128"):
        monkeypatch.setattr(sys, "argv", ["x", "--length", length, "--target", limit.replace(" ", ""), "--audio", sound])
        try:
            m.main()
        except SystemExit as e:
            return str(e)
        return capsys.readouterr().out
    for a, b in zip(fits, rate):
        minutes = int(a[0].split(":")[0])
        length = a[0] if minutes < 60 else f"{minutes // 60}:{minutes % 60:02}:00"
        for limit, said, kbit in zip(limits, a[1:], b[1:]):
            out = plan(length, limit)
            if said == "too long":
                assert "This cannot work" in out and not kbit
                continue
            assert f"picture {kbit.replace(',', '')} kbit/s" in out and f"resolution {said.split()[0]}," in out, (length, limit)
            assert {"": "quality: good", "soft": "fine for talks", "poor": "quality: poor"}[" ".join(said.split()[1:])] in out, (length, limit)
    of = {r[0]: [int(money(x)) for x in r[1:]] for r in need}
    assert int(25 * 8000 * 0.98 / 750) == 261 and int(25 * 8000 * 0.98 / 630) == 311 and int(100 * 8000 * 0.98 / 750) - 128 == 917
    assert of["240p"][0] <= 197 < of["360p"][0] and 247 < of["360p"][0] and of["540p"][0] <= 917 < of["720p"][0]
    assert "picture 197 kbit/s" in plan("12:30", "25MB", "64") and "resolution 240p" in plan("12:30", "25MB", "64") and "resolution 540p" in plan("12:30", "100MB")
    assert 18 <= 25 / 1.37 < 19 and 0.98 * 8000 == pytest.approx(7840)


def test_video_chapters(run):
    page, m = PAGES["video-chapters"], program("youtube-chapters", "chapters")
    transcript, chapters = re.findall(r"```\n(.*?)```", page, re.S)
    times = [x.split(" ")[0] for x in transcript.strip().split("\n")]
    lines = chapters.strip().split("\n")
    assert {x.split(" ")[0] for x in lines} <= set(times) and all(len(x.split(" ", 1)[1]) < 50 for x in lines)
    starts = [m.seconds(x.split(" ")[0]) for x in lines] + [m.seconds("9:40")]
    gaps = [b - a for a, b in zip(starts, starts[1:])]
    assert len(lines) == 7 and min(gaps) == 48 and gaps[-1] == 50 and m.seconds("9:40") - m.seconds("9:33") == 7
    good = run("youtube-chapters/chapters.py", "check", "c.txt", "--length", "9:40", ok=0, files={"c.txt": chapters})[1]
    assert "Ready to paste" in good
    for bad, said in (("0:12 Welcome\n1:00 a\n2:00 b\n", "must be 0:00"), ("0:00 a\n1:00 b\n", "at least three"), ("0:00 a\n4:10 b\n3:55 c\n", "is not later"), ("0:00 a\n2:00 b\n2:06 c\n", "only 6 seconds"), ("0:00 a\n5:00 b\n12:25 c\n", "only 5 seconds")):
        assert said in run("youtube-chapters/chapters.py", "check", "b.txt", "--length", "12:30", ok=1, files={"b.txt": bad})[1]
    assert m.show(m.seconds("75:30")) == "1:15:30"
