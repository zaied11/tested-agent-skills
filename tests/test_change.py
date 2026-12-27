"""change-check on small projects with git."""
import json
import subprocess

import pytest

CART = '''import os


def total(items):
    if not items:
        raise ValueError("empty")
    return sum(i["price"] for i in items)


def discount(value, percent):
    return value * (1 - percent / 100)


def label(name):
    return name.title()
'''
TESTS = '''from src.cart import total


def test_total():
    assert total([{"price": 5}]) == 5
    assert total([{"price": 5}, {"price": 6}]) == 11


def test_one():
    assert total([{"price": 1}]) == 1
'''


@pytest.fixture
def project(run):
    """project(before, after) makes a commit with the first files and then writes the others; None deletes a file."""
    def git(*w):
        subprocess.run(["git", "-C", str(run.dir), "-c", "user.name=t", "-c", "user.email=t@example.com", *w], check=True, capture_output=True)

    def write(files):
        for name, text in files.items():
            f = run.dir / name
            f.parent.mkdir(parents=True, exist_ok=True)
            f.unlink() if text is None else f.write_text(text, encoding="utf-8")

    def go(before, after, *args, commit=False):
        if not (run.dir / ".git").exists():
            git("init", "-q", "-b", "main")
        write(before)
        git("add", "-A")
        git("commit", "-qm", "before")
        write(after)
        if commit:
            git("add", "-A")
            git("commit", "-qm", "after")
        return run("change-check/change_check.py", ".", *args)
    return go


def test_quiet_changes(project):
    before = {"src/cart.py": CART, "src/app.py": "from src.cart import discount, label, total\n\nprint(discount(5, 2), label('a'), total([1]))\n", "tests/test_cart.py": TESTS, ".env.example": "A=1\n",
              "package.json": '{"dependencies": {"react": "^19.0.0"}}', "package-lock.json": "{}", "README.md": "Use `label` for names.\n"}
    after = {"src/cart.py": '''import os

KEY = os.environ["PAY_KEY"]


def total(items, currency):
    print("here", items)
    try:
        return sum(i["price"] for i in items)
    except Exception:
        pass


def discount(value, percent):
    # if percent > 100:
    #     raise ValueError(percent)
    # return value - 1;
    return value * (1 - percent / 100)  # type: ignore
''', "tests/test_cart.py": TESTS.replace("== 11", "== 12").replace('    assert total([{"price": 5}]) == 5\n', "").replace("def test_one", "@pytest.mark.skip\ndef test_one"),
             "package.json": '{"dependencies": {"react": "^19.0.0", "left-padd": "^1.0.0"}}', "a.orig": "x"}
    code, out = project(before, after)
    assert code == 1
    for part in ("label was removed, but 1 place still uses it: src/app.py:1", "total now needs 2 values, before at most 1; 2 calls did not change", "switches off the check of types", "src/cart.py:10  an error is caught and thrown away", 'refused, such as: raise ValueError("empty")', "1 check fewer than before",
                 "@pytest.mark.skip: this test does not run any more", "== 11  →  assert", "package-lock.json did not", "new package: left-padd", "PAY_KEY is missing in .env.example", "a.orig  does not belong", "a print for debugging", "3 lines of code as a comment"):
        assert part in out, part + "\n" + out


def test_javascript_and_secrets(project):
    before = {"src/price.ts": "export function net(a: number) { return a; }\nexport function gross(a: number) { return a * 1.2; }\n", "src/page.tsx": "import {\n  net,\n  gross,\n} from './price';\nexport const Page = () => <p>{net(1) + gross(2)}</p>;\n",
              "src/other.ts": "const gross = 144;\nexport const boxes = gross / 12;\n", "test/price.test.ts": "it('adds', () => { expect(net(1)).toBe(1); });\n"}
    after = {"src/price.ts": "export function net(a: number) { return a; }\n", "src/pay.ts": "const key = 'sk_live_" + "4eC39HqLyjWDarjtT1zdp7dc';\nfetch(url).catch(() => {});\n<<<<<<< HEAD\nlet a = 1;\n=======\nlet a = 2;\n>>>>>>> feature\n",
             "test/price.test.ts": "it.only('adds', () => { expect(net(1)).toBe(1); });\n"}
    code, out = project(before, after)
    assert "gross was removed, but 1 place still uses it: src/page.tsx:3" in out and "src/other.ts" not in out, out
    assert "src/pay.ts:1  a live key of Stripe (sk_live_4…)" in out and "4eC39HqL" not in out and out.count("a merge conflict that nobody solved") == 3
    assert "it.only: only this test runs" in out and "src/pay.ts:2  an error is caught and thrown away" in out


def test_good_change_is_left_alone(project):
    before = {"src/cart.py": CART, "src/app.py": "from src.cart import label\n\nprint(label('a'))\n", "tests/test_cart.py": TESTS}
    after = {"src/cart.py": CART.replace("def label(name):\n    return name.title()\n", "from src.names import label  # noqa: E402\n").replace("percent):", "percent, digits=2):").replace("# noqa: E402", ""), "src/names.py": "def label(name):\n    return name.title()\n",
             "tests/test_cart.py": TESTS + "\n\ndef test_empty():\n    with pytest.raises(ValueError):\n        total([])\n"}
    code, out = project(before, after, commit=True)
    assert code == 0 and "the last commit" in out and "nothing noticed" in out, out


def test_against_a_branch(project, run):
    project({"a.py": "x = 1\n"}, {})
    subprocess.run(["git", "-C", str(run.dir), "checkout", "-qb", "work"], check=True)
    code, out = project({"a.py": "x = 2\n"}, {"b.py": "def a(:\n"}, "--against", "main")
    assert code == 1 and "since main: 2 files" in out and "b.py:1  cannot be read any more" in out
    code, out = run("change-check/change_check.py", ".", "--against", "nowhere")
    assert code == 1 and "git does not know nowhere" in out
