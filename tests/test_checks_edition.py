"""The text edition in directory/checks: its tables are up to date, whoever follows them gets what the programs say, and the sums in its examples are right."""
import json
import math
import random
import re

from conftest import ROOT, SKILLS
from test_directory import load, program, rows, section

EDITION = ROOT / "directory" / "checks"
PAGES = {p.parent.name: p.read_text(encoding="utf-8") for p in [*EDITION.glob("skills/*/SKILL.md"), *(ROOT / "more-pages" / n / "SKILL.md" for n in ("notes-review", "risky-commands", "skill-review", "skill-safety"))]}
CONTRAST = (EDITION / "skills/page-review/references/contrast.md").read_text(encoding="utf-8")
COMMANDS = (ROOT / "more-pages/risky-commands/references/commands.md").read_text(encoding="utf-8")
number = lambda x: float(x.replace(",", ""))


def test_only_text_and_pictures():
    for f in (p for p in EDITION.rglob("*") if p.is_file()):
        data = f.read_bytes()
        assert len(data) < 256 * 1024, f
        if f.suffix != ".png":
            assert f.suffix in (".md", ".json", ".txt") or f.name == "LICENSE", f
            assert not data.startswith(b"#!") and b"\0" not in data and data.decode("utf-8"), f
    assert (EDITION / "LICENSE").read_bytes() == (ROOT / "LICENSE").read_bytes()
    about = json.loads((EDITION / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    for link in ("documentationUrl", "privacyPolicyUrl"):
        assert (ROOT / about[link].split("/blob/main/")[1]).exists(), link
    inside = {p.parent.name for p in EDITION.glob("skills/*/SKILL.md")}
    assert len(PAGES) == 10 and len(inside) == 6 and not set(PAGES) & set(SKILLS), "npx skills finds skills by name, so the text edition needs names of its own"
    for name, page in PAGES.items():
        front = page.split("---\n")[1]
        assert re.findall(r"^(\w[\w-]*):", front, re.M) == ["name", "description"] and f"name: {name}\n" in front
        assert 80 <= len(re.search(r'description: "(.*)"', front)[1]) <= 260, name
        assert not re.search(r"scripts/|\brun\b|\bexecute\b|\binstall\b(?! |ing|ed|s)", page), "the text edition has no programs and runs none"
        folder = EDITION / "skills" / name if name in inside else ROOT / "more-pages" / name
        there = {f.name for f in folder.glob("references/*")}
        assert set(re.findall(r"`references/([^`]+)`", page)) == there, name
    text = (EDITION / "README.md").read_text(encoding="utf-8")
    assert set(re.findall(r"^- \*\*([\w-]+)\*\*: ", text, re.M)) == inside and text.count('\n- "') >= 3


def test_tables_are_up_to_date():
    for name, text in load(ROOT / "make_check_tables.py").tables().items():
        assert (ROOT / name).read_text(encoding="utf-8") == text, "run: python make_check_tables.py"


def test_contrast_by_hand():
    """Looks up both colors in the table of the page, adds, multiplies and compares, as the page says."""
    table = {r[0]: [float(x) for x in r[1:]] for r in rows(CONTRAST.split("## Any two colors")[1])}
    assert len(table) == 256
    look = lambda c: round(sum(table[c[2 * i:2 * i + 2]][i] for i in range(3)), 4)
    right = program("color-contrast-fixer", "contrast")
    ratio = lambda a, b: right.ratio(*(right.parse("#" + x)[:3] for x in (a, b)))
    r, close = random.Random(4), 0
    for _ in range(5000):
        a, b = (f"{r.randrange(1 << 24):06x}" for _ in range(2))
        low, high = sorted((look(a) + 0.05, look(b) + 0.05))
        for least in (4.5, 3):
            if abs(high - low * least) < 0.005:
                close += 1  # the page says: this table cannot decide it
            else:
                assert (high >= low * least) == (ratio(a, b) >= least), (a, b, least)
    assert close < 300
    for back, small, large in rows(CONTRAST.split("## Gray text")[1].split("\n## ")[0]):
        step = -1 if back > "#888888" else 1
        for gray, least in ((small, 4.5), (large, 3)):
            other = f"{int(gray[1:3], 16) - step:02x}" * 3
            assert ratio(gray[1:], back[1:]) >= least > ratio(other, back[1:]), (back, gray)


def test_tailwind_shades():
    m = load(ROOT / "make_check_tables.py")
    right = program("color-contrast-fixer", "contrast")
    ratio = lambda a, b: right.ratio(*(right.parse("#" + x)[:3] for x in (a, b)))
    table = rows(CONTRAST.split("## Tailwind")[1].split("\n## ")[0])
    assert len(table) == 22
    for colors in (m.palette(m.THREE), m.palette(m.FOUR)):
        gray = dict(zip(m.SHADES, colors["gray"]))
        for hue, *shades in table:
            of = dict(zip(map(str, m.SHADES), colors[hue]))
            for shade, back, least in zip(shades, ("ffffff", "ffffff", gray[50], gray[100], gray[900], "000000"), (4.5, 3, 4.5, 4.5, 4.5, 4.5)):
                assert ratio(of[shade], back) >= least, (hue, shade, back)


def test_risky_commands():
    """Every mark comes from the guard, and no safer way is itself marked stop."""
    guard = program("command-guard", "guard")
    judge = lambda text: [x[0] for x in guard.Guard(at="/work/shop", home="/home/me").check(text)]
    assert {r[1] for part in re.split(r"^## ", COMMANDS, flags=re.M)[1:] for r in rows(part)} == {"stop", "ask"}
    safer = [r[3] for part in re.split(r"^## ", COMMANDS, flags=re.M)[1:] for r in rows(part)]
    named = [m for x in safer for m in re.findall(r"\b((?:git|aws|npm|kubectl|docker|terraform|crontab|gh|pg_dump|mongodump)(?: [a-zA-Z0-9./:>-]+)*?)(?= (?:keeps?|shows?|lists?|refuses?|brings|has|needs|sends)\b)", x)]
    assert len(safer) == 51 and len(named) >= 20
    for command in named:
        assert "deny" not in judge(command), command


def test_numbers_in_the_examples():
    bugs = PAGES["bug-halving"]
    assert [(number(a), int(b)) for a, b in rows(bugs.split("## Steps")[0])] == [(n, math.ceil(math.log2(n))) for n in (10, 100, 1000, 10000, 1000000)]
    for fails, good in rows(section(bugs, "Bugs that come and go")):
        one, of = map(int, re.findall(r"\d+", fails))
        assert int(good) == math.ceil(math.log(0.05) / math.log(1 - one / of)), fails
    low, high, tries, bad = 1, 2000, 0, 1300
    told = rows(section(bugs, "Example"))
    while high > low:
        middle = (low + high) // 2
        same = low <= bad <= middle
        if tries < len(told):
            assert [int(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", told[tries][1])] == [low, middle] and (told[tries][2] == "the same error") == same
        low, high, tries = (low, middle, tries + 1) if same else (middle + 1, high, tries + 1)
    assert f"After {tries} tries one order is left" in bugs
    plan = section(PAGES["plan-questions"], "Example")
    table = rows(plan)
    assert sum(number(r[4]) for r in table if r[4]) == 18800 and "18,800 of 20,000" in plan and "1,200 left" in plan
    rests = {r[0]: re.findall(r"\d+", r[3]) for r in table}
    open_again, todo = set(), ["2"]
    while todo:
        n = todo.pop()
        for later in (k for k, v in rests.items() if n in v):
            open_again.add(later)
            todo.append(later)
    assert open_again == {"3", "5", "7"} and "so 3 and\n5 are open again, and with 3 also 7" in plan
    assert round(1240 / 1.08) == 1148 and "1,240 ÷ 1.08 = 1,148" in PAGES["source-check"] and round(61 / 80 * 100) == 76


def test_mistakes_in_the_example():
    """The four small mistakes of the page test-gaps, tried with its two old and its two new tests."""
    wrong = {">": lambda t: 0 if t > 100 else 5, "101": lambda t: 0 if t >= 101 else 5, "99": lambda t: 0 if t >= 99 else 5, "6": lambda t: 0 if t >= 100 else 6}
    old, new = {150: 0, 20: 5}, {100: 0, 99.99: 5}
    seen = lambda tests: {k for k, f in wrong.items() if any(f(t) != result for t, result in tests.items())}
    assert seen(old) == {"6"} and seen({**old, **new}) == set(wrong)
    assert "Four mistakes, one noticed. With the two new tests all four." in PAGES["test-gaps"]


def test_no_fault_is_missing():
    """The page names every kind of fault that the programs of the same subject look for."""
    page, change = (" ".join(PAGES[n].lower().split()) for n in ("page-review", "change-review"))
    for word in ("reacts to a click", "alt", "without a label", "only an icon", "under 12 px", "under 16 px", "under 24 px", "no language", "zoom forbidden", "pasting blocked", "focus ring", "h1", "prefers-reduced-motion",
                 "start and end", "letters in arabic", "without width and height", "gif", "@import", "transition: all", "100vh", "purple gradient", "stripe", "emoji", "under the mouse", "fade in", "rounded box", "invented proof"):
        assert word in page, word
    for word in ("merge conflict", "password", "one more value", "still used", "expected result", "fewer checks", "`skip`", "always true", "tolerance", "caught error", "refused before", "coverage", "certificates", "when it is tested",
                 "lock file", ".env.example", "database step", "debugging", "remarks", "large files"):
        assert word in change, word
