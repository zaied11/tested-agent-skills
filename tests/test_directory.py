"""The text edition in directory/: nothing but text and pictures, up to date, and its written rules give what the programs give."""
import importlib.util
import json
import random
import re
import shutil
import subprocess
from bisect import bisect_right
from datetime import date, timedelta
from decimal import Decimal

import pytest

from conftest import ROOT, SKILLS

EDITION = ROOT / "directory" / "arabic"
PAGES = {p.parent.name: p.read_text(encoding="utf-8") for p in EDITION.glob("skills/*/SKILL.md")}


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def program(skill, script):
    return load(SKILLS[skill] / "scripts" / f"{script}.py")


def rows(text):
    """The cells of every table line, without the head and the line under it."""
    lines = [line.strip().strip("|").split("|") for line in text.splitlines() if line.lstrip().startswith("|")]
    rule = next(i for i, cells in enumerate(lines) if set("".join(cells)) == {"-"})
    return [[c.strip() for c in cells] for cells in lines[rule + 1:]]


def section(text, title):
    return re.search(rf"^## {re.escape(title)}\n(.*?)(?=^## |\Z)", text, re.S | re.M)[1]


def test_only_text_and_pictures():
    text = 0
    for f in (p for p in EDITION.rglob("*") if p.is_file()):
        data = f.read_bytes()
        if f.suffix == ".png":
            continue
        assert f.suffix in (".md", ".txt", ".json") or f.name == "LICENSE", f
        assert not data.startswith(b"#!") and b"\0" not in data and data.decode("utf-8"), f
        text += len(data)
    assert text < 500_000
    assert (EDITION / "LICENSE").read_bytes() == (ROOT / "LICENSE").read_bytes()
    about, other = (json.loads((p / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")) for p in (EDITION, ROOT / "plugins" / "arabic"))
    assert about["name"] == other["name"]
    assert {p.name for p in (ROOT / "plugins" / "arabic" / "skills").iterdir()} == set(PAGES)
    for link in ("documentationUrl", "privacyPolicyUrl"):
        assert (ROOT / about[link].split("/blob/main/")[1]).exists(), link
    for name, page in PAGES.items():
        front = page.split("---\n")[1]
        assert re.findall(r"^(\w[\w-]*):", front, re.M) == ["name", "description"] and f"name: {name}\n" in front
        assert not re.search(r"scripts/|\brun\b|\bexecute\b", page), "the text edition has no programs and runs none"
        for path in re.findall(r"`(references/[^`]+)`", page):
            assert (EDITION / "skills" / name / path).exists(), path


def test_tables_are_up_to_date():
    for name, text in load(ROOT / "make_tables.py").tables().items():
        assert (ROOT / name).read_text(encoding="utf-8") == text, "run: python make_tables.py"


class Book:
    """Writes an amount with nothing but the words and rules on the page."""

    def __init__(self):
        page = PAGES["amount-in-words"]
        tables = (EDITION / "skills/amount-in-words/references/currencies.md").read_text(encoding="utf-8")
        numbers = rows(section(page, "Number words").split("- Tens")[0])
        self.ones = [[w for r in numbers[:3] for w in r[k].split("، ")] for k in (1, 2)]
        self.teens = [numbers[3][k].split("، ") for k in (1, 2)]  # 11 and 12
        self.after_tens = [{int(n) % 10: w.split(" و")[0] for r in (numbers[5], numbers[7]) for n, w in zip(re.findall(r"\d+", r[0]), r[k].split("، "))} for k in (1, 2)]
        self.tens, self.hundreds = (re.search(rf"- {n}: (.*)", page)[1].split("، ") for n in ("Tens", "Hundreds"))
        self.scales = [(r[0], r[1], r[2].split()[-1], r[3].split()[-1]) for r in rows(section(page, "Number words").split("counted themselves:")[1])]
        self.money = {r[0]: r[1:] for r in rows(tables.split("## Small units")[0])}
        self.small = {r[0]: r for r in rows(section(tables, "Small units"))}

    def group(self, n, k):
        out, r = [self.hundreds[n // 100 - 1]] if n >= 100 else [], n % 100
        if 1 <= r <= 10:
            out.append(self.ones[k][r - 1])
        elif 11 <= r <= 12:
            out.append(self.teens[k][r - 11])
        elif 13 <= r <= 19:
            out.append(f"{self.ones[k][r - 11]} {self.teens[k][0].split()[1]}")
        elif r:
            out += [self.after_tens[k].get(r % 10, self.ones[k][r % 10 - 1])] if r % 10 else []
            out.append(self.tens[r // 10 - 2])
        return out

    def scaled(self, g, scale):
        r = g % 100
        if g > 100 and r in (1, 2):
            return self.scaled(g - r, scale) + [scale[r - 1]]
        if g <= 2:
            return [scale[g - 1]]
        count = "مئتا" if g == 200 else " و".join(self.group(g, 0))
        return [f"{count} {scale[0 if not r else 2 if r <= 10 else 3]}"]

    def counted(self, n, forms, k):
        one, two, few, many = forms
        if n <= 2:
            return (f"صفر {one}", f"{one} {self.ones[k][0]}", two)[n]
        r = n % 100
        if r in (1, 2):
            return f"{self.counted(n - r, forms, k)} و{self.counted(r, forms, k)}"
        parts, left = [], n // 1000
        for scale in self.scales:
            parts, left = (self.scaled(left % 1000, scale) if left % 1000 else []) + parts, left // 1000
        text = " و".join(parts + self.group(n % 1000, k))
        return f"{text} {few if r <= 10 else many}" if r else f"{re.sub('(?<=ا)ن$|ًا$', '', text)} {one}"

    def write(self, amount, code):
        *forms, gender, unit = self.money[code]
        per, name = unit.split(" ", 1)
        whole, part = divmod(int(amount * int(per)), int(per))
        *small, small_gender = self.small[name]
        out = [self.counted(whole, forms, gender == "feminine")] if whole or not part else []
        out += [self.counted(part, small, small_gender == "feminine")] if part else []
        return f"فقط {' و'.join(out)} لا غير"


def test_written_rules_for_amounts():
    book, m, rng, done = Book(), program("amount-in-words", "amount_words"), random.Random(1448), 0
    assert list(book.money) == list(m.MONEY)
    for code, money in book.money.items():
        per = int(money[5].split()[0])
        amounts = [Decimal(n) for n in range(1300)] + [Decimal(n) / per for n in range(per)]
        for _ in range(1200):
            n = rng.randrange(10 ** rng.randrange(4, 15))
            n = n // 1000 * 1000 + rng.choice((0, 1, 2, 100, 200, 101, 202)) if rng.random() < .3 else n
            n = n // 10 ** 6 * 10 ** 6 + rng.choice((0, 1000, 2000, 101000, 102000, 200000, 202000)) if rng.random() < .3 else n
            amounts.append(n + Decimal(rng.randrange(per)) / per)
        for amount in amounts:
            assert book.write(amount, code) == m.write(amount, code, "ar"), (amount, code)
        done += len(amounts)
    assert done > 50_000


def test_written_steps_for_dates():
    h = program("hijri-date-converter", "hijri")
    folder = EDITION / "skills/hijri-date-converter/references"
    years = {int(y): [date.fromisoformat(d) for d in days.split()] for y, days in re.findall(r"^- (\d{4}): (.*)$", (folder / "all-years.md").read_text(encoding="utf-8"), re.M)}
    near = {int(r[0]): [c.split() for c in r[1:]] for r in rows((folder / "years-1445-1460.md").read_text(encoding="utf-8"))}
    for y, cells in near.items():
        assert [date.fromisoformat(d) for d, _ in cells] == years[y] and all(f"{date.fromisoformat(d):%a}" == w for d, w in cells)
    firsts = sorted((d, y, k) for y, days in years.items() for k, d in enumerate(days, 1))
    starts, day = [f[0] for f in firsts], firsts[0][0]
    while day <= h.STARTS[-1] - timedelta(1):
        first, y, k = firsts[bisect_right(starts, day) - 1]  # the latest first day that is not after the date
        assert h.to_hijri(day) == (y, k, (day - first).days + 1), day
        day += timedelta(1)
    for n, names in enumerate(h.MONTHS, 1):
        assert f"| {n} | {names[0]} | {names[1]} |" in PAGES["hijri-date-converter"]


def test_cleaning_examples():
    m = program("arabic-text-cleaner", "clean_ar")
    for fault, before, after in rows(PAGES["arabic-text-cleaner"]):
        assert m.clean(before)[0] == after, fault


def test_plural_pattern():
    m = program("arabic-plural-check", "arabic_plural_check")
    pattern = re.search(r"`(\{count, plural, .*)`", PAGES["arabic-plural-check"])[1]
    [(variable, cases)] = m.plurals(pattern)
    assert list(cases) == [r[0] for r in rows(PAGES["arabic-plural-check"])] and m.problem("files", variable, cases) is None


def test_search_table():
    """Whoever changes a text line by line as the table says gets what the program gives."""
    page, fold = PAGES["arabic-search-fold"], program("arabic-search-fold", "arabic_fold").fold
    change = {}
    for left, right in rows(section(page, "The table")):
        codes = [int(x, 16) for x in re.findall(r"U\+([0-9A-F]{4})", left)]
        if " to U+" in left:
            codes += range(codes[0], codes[1] + 1)
        if codes:
            assert right == "nothing"
            change.update(dict.fromkeys(codes, None))
        elif re.search(r"[\u0600-\u06FF]", left):
            old, new = left.split(), right.split()
            change.update({ord(x): new[i] if len(new) > 1 else right for i, x in enumerate(old)})
        elif left == "A to Z":
            change.update({x: chr(x + 32) for x in range(65, 91)})
        else:
            assert left.startswith("several spaces") and right.startswith("one space, and none at the beginning")
    ours = lambda text: re.sub(r"[ \t\n]+", " ", text.translate(change)).strip(" ")
    pairs = rows(section(page, "Pairs for the test"))
    assert len(pairs) == 6 and all(ours(a) == ours(b) == fold(a) and a != b for a, b in pairs)
    r = random.Random(9)
    signs = [chr(x) for x in range(0x600, 0x700) if chr(x).isprintable()] + list("  \t\nAbZ09.,-")
    for _ in range(5000):
        text = "".join(r.choice(signs) for _ in range(r.randint(1, 25)))
        assert ours(text) == fold(text), text


def test_nothing_starts_or_fetches_a_program():
    """What the directory refuses from people it has not verified, also when it stands in a text."""
    fetches = r"!`|\b(npm|pnpm|yarn|pip3?|pipx|brew|apt(-get)?|cargo|gem|uv) (install|add|i)\b|\b(npx|bunx|uvx|wget|curl)\b|\$\{?[A-Z_]{3,}|process\.env|os\.environ|PRIVATE KEY|<script|eval\("
    for f in (ROOT / "directory").rglob("*.md"):
        found = re.search(fetches, f.read_text(encoding="utf-8"))
        assert not found, f"{f}: {found[0]}"
        assert f.name not in ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md") and ".claude" not in f.parts, f


EDITIONS = ("arabic", "checks", "deploy", "desk", "home", "pages", "shop", "world")


def points(text):
    """The headings of the points in a privacy policy, first the English ones, then the Arabic ones."""
    return [re.findall(r"^- \*\*(.+?):\*\*", part, re.M) for part in text.split("## سياسة الخصوصية بالعربية")]


def test_the_privacy_policy_says_what_the_plugin_does():
    """The second statement of the portal. Both languages have the same points in the same order."""
    same = {"What it reads": "ما تقرؤه", "What it stores": "ما تخزّنه", "What it changes": "ما تغيّره", "What it sends": "ما ترسله",
            "What it never asks for": "ما لا تطلبه أبدًا", "What the author sees": "ما يراه صاحب الإضافة", "What Claude does with your conversation": "محادثتك مع Claude"}
    for edition in EDITIONS:
        english, arabic = points((ROOT / "directory" / edition / "PRIVACY.md").read_text(encoding="utf-8"))
        assert [same[x] for x in english] == arabic, edition
        assert set(same) - set(english) <= {"What it never asks for"}, edition


def test_no_step_has_anything_started_or_looked_up():
    """The third statement: a program or test of a project is started by the user, and nobody opens the web without being asked."""
    orders = r"\b(start|launch|execute|run|repeat|install|download|open)s? (the|your|its|all|every|each|a|an|it|them|this)\b.{0,40}\b(tests?|programs?|scripts?|servers?|apps?|site|links?|browser|command)\b"
    lookups = r"(?<!Claude )\b(on|in|from) the (web|internet)\b|\bonline\b|\bsearch engine\b|\b[Ll]ook up facts\b"
    asked = r"\buser\b|\bnobody\b|\bnever\b|\bnothing\b|\b[Dd]o not\b"
    for f in [*(ROOT / "directory").glob("*/skills/**/*.md"), *(ROOT / "more-pages").glob("*/**/*.md")]:
        body = f.read_text(encoding="utf-8").split("---\n", 2)[-1]
        for sentence in re.split(r"(?<=[.:?!])\s+(?=[A-Z0-9*|-])", re.sub(r"\n +", " ", body)):
            if re.search(orders, sentence) or re.search(lookups, sentence):
                assert re.search(asked, sentence) or sentence.startswith("|") or "starts a p" in sentence, f"{f}: {sentence}"
    checks = {p.parent.name: p.read_text(encoding="utf-8") for p in [*(ROOT / "directory/checks/skills").glob("*/SKILL.md"), *(ROOT / "more-pages").glob("*/SKILL.md")]}
    for name in ("change-review", "test-gaps", "bug-halving", "skill-safety"):
        assert re.search(r"\bstarts? nothing\b", " ".join(checks[name].split())), name
    assert "Change nothing yourself" in checks["notes-review"], "notes steer Claude in later conversations, so only the user changes them"


def test_what_the_policy_asks_of_the_pages():
    """Help, support, a way to report security problems, examples to try, and the notices of everybody whose work is in here."""
    notices = {"arabic/skills/hijri-date-converter/THIRD-PARTY.txt": "Mohammed Alshehri", "world/skills/bank-details/THIRD-PARTY.txt": "Martin Domke",
               "world/skills/numbers-dates-money/references/unicode-license.txt": "Unicode, Inc.", "checks/skills/page-review/THIRD-PARTY.txt": "Tailwind Labs"}
    for name, owner in notices.items():
        text = (ROOT / "directory" / name).read_text(encoding="utf-8")
        assert owner in text and "Permission is hereby granted" in text, name
    assert all(x in (ROOT / "SECURITY.md").read_text(encoding="utf-8") for x in ("Report a vulnerability", "بالعربية"))
    for edition in EDITIONS:
        text = (ROOT / "directory" / edition / "README.md").read_text(encoding="utf-8")
        about = json.loads((ROOT / "directory" / edition / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        assert len(re.findall(r'^- "', section(text, "Try asking"), re.M)) >= 3, edition
        for part in ("Privacy", "If something does not work", "License"):
            assert section(text, part).strip(), (edition, part)
        assert about["privacyPolicyUrl"] in text and "/blob/main/SECURITY.md" in text and "/issues/new" in text and "not affiliated with Anthropic" in text, edition
        assert about["supportUrl"].startswith("https://") and about["license"] == "MIT", edition


def test_a_scanner_sees_only_text():
    """The directory looks at the first signs of a file, not at its name: a page that begins like a program is refused."""
    if not shutil.which("file"):
        pytest.skip("the program file is not here")
    for f in (p for p in (ROOT / "directory").rglob("*") if p.is_file()):
        kind = subprocess.run(["file", "--brief", "--mime-type", str(f)], capture_output=True, text=True).stdout.strip()
        assert kind == {".png": "image/png", ".json": "application/json"}.get(f.suffix, "text/plain"), f"{f}: {kind}"


def test_readme():
    text = (EDITION / "README.md").read_text(encoding="utf-8")
    assert re.findall(r"^- \*\*([\w-]+)\*\*: ", text, re.M) and set(re.findall(r"^- \*\*([\w-]+)\*\*: ", text, re.M)) == set(PAGES)
