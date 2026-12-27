#!/usr/bin/env python3
"""Corner a bug by running a command again and again: how often it fails, the smallest input, the first bad commit, the one item that breaks it.

  python bug.py repeat --test "npm test -- cart" --times 30
  python bug.py shrink order.json --test "python app.py {}"
  python bug.py first --good v1.2 --test "python -m pytest -q tests/test_cart.py"
  python bug.py which items.txt --test "python -m pytest -q {} tests/test_cart.py"

{} is where the file or the items go. The command has to fail (any exit code but 0) when the bug is there. Your files are never changed.
"""
import argparse
import csv
import hashlib
import io
import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def run(command, seconds, at=None):
    """(exit code or None when it took too long, output, seconds)"""
    more = {"start_new_session": True} if os.name != "nt" else {}
    t = time.time()
    p = subprocess.Popen(command, shell=True, cwd=at, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}, **more)
    try:
        out = p.communicate(timeout=seconds)[0].decode("utf-8", "replace")
        return p.returncode, out, time.time() - t
    except subprocess.TimeoutExpired:
        if os.name != "nt":
            os.killpg(p.pid, signal.SIGKILL)
        else:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        p.communicate()
        return None, "", time.time() - t


def mark(out):
    """What a failure is recognized by: the kind of error, without the numbers and paths that change."""
    kinds = re.findall(r"^(?:E\s+|\s*(?:Caused by|Uncaught|thrown|panicked|fatal|Exception in thread \S+)[: ]+)*((?:[A-Za-z_]\w*\.)*[A-Z]\w*(?:Error|Exception|Fault|Failure|Panic|Warning|Interrupt))\b", out, re.M)
    if kinds:
        return kinds[-1]
    lines = [x.strip() for x in out.splitlines() if re.search(r"error|fail|panic|assert|segmentation|abort|cannot|invalid", x, re.I)]
    return re.sub(r"\d+|0x[0-9a-f]+|(/[\w.-]+)+|\"[^\"]*\"|'[^']*'", "#", lines[-1])[:100] if lines else ""


class Bug:
    """Whether the command still shows the same bug."""

    def __init__(self, a, base=None):
        self.test, self.says, self.hangs, self.tries, self.seen, self.limit = a.test, a.says, a.hangs, 0, {}, a.tries
        self.seconds = a.hangs or 600
        self.code, self.sign = None, a.says

    def same(self, code, out):
        if self.hangs:
            return code is None
        if code in (0, None):
            return False
        if self.says:
            return self.says in out
        return code == self.code and (not self.sign or mark(out) == self.sign)

    def learn(self, command, at=None):
        """See the bug once, to know what to look for."""
        code, out, took = run(command, self.seconds, at)
        self.tries += 1
        if self.hangs:
            if code is not None:
                sys.exit(f"error: the command ended after {took:.1f} seconds, so it does not hang for {self.hangs} seconds")
            return print(f"it hangs; looking for the smallest case that runs longer than {self.hangs} seconds")
        if code == 0:
            sys.exit("error: the command succeeds, so the bug does not show. It has to fail with the bug and end with 0 without it. Output:\n" + out[-600:])
        if code is None:
            sys.exit("error: the command did not end within 10 minutes; for a bug that hangs use --hangs SECONDS")
        self.code, self.sign = code, "" if self.says else mark(out)
        if self.says and self.says not in out:
            sys.exit(f"error: it fails, but \"{self.says}\" does not stand in the output:\n{out[-600:]}")
        self.seconds = max(10, took * 10)
        print(f"the bug: exit code {code}" + (f", {self.says or self.sign}" if self.says or self.sign else "") + f", after {took:.1f} seconds", flush=True)

    def shows(self, key, command, at=None):
        key = hashlib.sha256(key).digest()
        if key not in self.seen:
            if self.tries >= self.limit:
                return False
            self.tries += 1
            self.seen[key] = self.same(*run(command, self.seconds, at)[:2])
        return self.seen[key]


def smallest(items, shows):
    """The fewest items that still show the bug (delta debugging): large parts are tried first, single items last."""
    items, parts = list(items), 2
    if not items or shows([]):
        return []
    while len(items) >= 2:
        size = math.ceil(len(items) / parts)
        pieces = [items[i:i + size] for i in range(0, len(items), size)]
        hit = next((p for p in pieces if len(pieces) > 1 and shows(p)), None) if parts <= 2 or len(pieces) == len(items) and len(items) < 9 else None
        if hit is not None:
            items, parts = hit, 2
            continue
        kept, i = list(pieces), 0
        while i < len(kept) and len(kept) > 1:  # leave out one part after the other
            rest = [x for j, p in enumerate(kept) if j != i for x in p]
            if shows(rest):
                kept.pop(i)
            else:
                i += 1
        less = [x for p in kept for x in p]
        if size == 1 and len(less) == len(items):
            break
        parts = max(2, min(len(less), 2 * len(kept))) if len(less) == len(items) or size > 1 else len(less)
        items = less
    return items


def shrink_value(value, shows, path="", places=None):
    """The smallest JSON value that still shows the bug. shows(value) tries it in its place; places collects where the rest stood."""
    if isinstance(value, dict):
        keys = smallest(value, lambda ks: shows({k: value[k] for k in ks}))
        value = {k: value[k] for k in value if k in keys}
        for k in list(value):
            value[k] = shrink_value(value[k], lambda v, k=k: shows({**value, k: v}), f"{path}.{k}" if path else str(k), places)
    elif isinstance(value, list):
        kept = smallest(range(len(value)), lambda ix: shows([value[i] for i in ix]))
        value = [value[i] for i in kept]
        for i, old in enumerate(kept):
            value[i] = shrink_value(value[i], lambda v, i=i: shows([*value[:i], v, *value[i + 1:]]), f"{path}[{old}]", places)
    elif isinstance(value, str) and len(value) > 20:  # a short text is probably what matters, so it stays as it is
        value = "".join(smallest(value, lambda cs: shows("".join(cs))))
    if places is not None and not isinstance(value, (dict, list)) or value in ({}, []):
        places.append(path)
    return value


def shrink(a):
    path = Path(a.file)
    if not path.is_file():
        sys.exit(f"error: {path} does not exist")
    if "{}" not in a.test:
        sys.exit("error: write {} into --test where the name of the file belongs")
    raw, bug, end = path.read_bytes(), Bug(a), path.suffix
    with tempfile.TemporaryDirectory(prefix="shrink-") as d:
        trial = Path(d) / path.name
        command = a.test.replace("{}", subprocess.list2cmdline([str(trial)]) if os.name == "nt" else "'" + str(trial).replace("'", "'\\''") + "'")

        def shows(data):
            data = data if isinstance(data, bytes) else data.encode("utf-8", "surrogateescape")
            trial.write_bytes(data)
            return bug.shows(data, command)

        trial.write_bytes(raw)
        bug.learn(command)
        bug.seen[hashlib.sha256(raw).digest()] = True
        if shows(b""):
            sys.exit("an empty file fails in the same way: the bug does not come from the content of this file")
        text = raw.decode("utf-8", "surrogateescape")
        mark_, best, kind, places = "\r\n" if "\r\n" in text else "\n", text, "text", []
        try:
            value = json.loads(text) if text.lstrip()[:1] in "[{" else None
        except ValueError:
            value = None
        if value is not None:
            write = next((w for w in (lambda v: json.dumps(v, ensure_ascii=False, indent=1), lambda v: json.dumps(v)) if shows(w(value))), None)
            if write:
                kind, best = "JSON", write(shrink_value(value, lambda v: shows(write(v)), "", places))
        if kind == "text" and end.lower() in (".csv", ".tsv"):
            sep = "\t" if end.lower() == ".tsv" else max(",;\t|", key=text.split("\n", 1)[0].count)
            rows = list(csv.reader(io.StringIO(text), delimiter=sep))

            def table(rs):
                b = io.StringIO()
                csv.writer(b, delimiter=sep, lineterminator=mark_).writerows(rs)
                return b.getvalue()

            if len(rows) > 1 and shows(table(rows)):
                kind = "table"
                kept = smallest(range(1, len(rows)), lambda ix: shows(table([rows[0], *(rows[i] for i in ix)])))
                places = [f"row {i + 1}" for i in kept]
                rows = [rows[0], *(rows[i] for i in kept)]
                columns = smallest(range(max(map(len, rows))), lambda cs: shows(table([[r[c] for c in cs if c < len(r)] for r in rows])))
                best = table([[r[c] for c in columns if c < len(r)] for r in rows])
        if kind == "text":
            lines = best.splitlines(keepends=True)
            kept = smallest(range(len(lines)), lambda ix: shows("".join(lines[i] for i in ix)))
            best, places = "".join(lines[i] for i in kept), [f"line {i + 1}" for i in kept]
            if len(best) < 6000:
                best = "".join(smallest(re.findall(r"\w+|\s+|[^\w\s]", best), lambda ws: shows("".join(ws))))
            if len(best) < 600:
                best = "".join(smallest(best, lambda cs: shows("".join(cs))))
    target = Path(a.out) if a.out else path.with_name(f"{path.stem}.small{end}")
    if target.resolve() == path.resolve():
        sys.exit("error: --out must be another file")
    data = best.encode("utf-8", "surrogateescape")
    target.write_bytes(data)
    print(f"{len(raw):,} bytes became {len(data):,}, after {bug.tries} runs" + (f"; stopped at {a.tries}, --tries allows more" if bug.tries >= a.tries else ""))
    if 0 < len(places) <= 12:
        print("it stood in: " + ", ".join(places))
    print(f"written to {target}")
    if len(data) < 1500:
        print("\n" + data.decode("utf-8", "backslashreplace"))


def repeat(a):
    limit = a.hangs or 600
    with ThreadPoolExecutor(a.jobs) as pool:
        results = list(pool.map(lambda _: run(a.test, limit), range(a.times)))
    failed = [(c, o) for c, o, _ in results if c != 0 and (not a.says or a.says in o or c is None)]
    times = sorted(t for *_, t in results)
    n, f = len(results), len(failed)
    print(f"{f} of {n} runs failed; they took {times[0]:.1f} to {times[-1]:.1f} seconds, half of them less than {times[n // 2]:.1f}")
    for sign, k in Counter("took too long" if c is None else f"exit code {c}" + (f", {mark(o)}" if mark(o) else "") for c, o in failed).most_common(8):
        print(f"  {k} times: {sign}")
    if not f:
        print(f"With {n} good runs in a row you can be 95% sure that it fails in less than {min(100, 300 / n):.1f}% of all runs.")
        if a.jobs == 1:
            print("Try --jobs 8 as well: bugs of timing often show only when the computer is busy.")
        sys.exit(0)
    if f == n:
        print("It fails every time. That is the best case: go on with shrink or first.")
    else:
        p = f / n
        need = math.ceil(math.log(0.05) / math.log(1 - p))
        print(f"It fails about {100 * p:.0f}% of the time. After a repair it takes {need} good runs in a row to be 95% sure that it is gone.")
    sys.exit(1)


def first(a):
    git = lambda *w, at=".": subprocess.run(["git", "-C", str(at), *w], capture_output=True, text=True, encoding="utf-8", errors="replace")
    top = git("rev-parse", "--show-toplevel")
    if top.returncode:
        sys.exit("error: this is not a folder with git")
    top, inside = Path(top.stdout.strip()), git("rev-parse", "--show-prefix").stdout.strip()
    for name in (a.good, a.bad):
        if git("rev-parse", "--verify", "-q", f"{name}^{{commit}}").returncode:
            sys.exit(f"error: git does not know {name}")
    commits = git("rev-list", "--reverse", "--first-parent", f"{a.good}..{a.bad}").stdout.split()
    if not commits:
        sys.exit(f"error: there is no commit between {a.good} and {a.bad}")
    bug = Bug(a)
    with tempfile.TemporaryDirectory(prefix="first-") as d:
        tree = Path(d) / "tree"
        made = git("worktree", "add", "--detach", str(tree), a.bad)
        if made.returncode:
            sys.exit(f"error: {made.stderr.strip()}")
        try:
            for at, folders, _ in os.walk(top):  # installed packages are only linked
                for f in [f for f in folders if f in ("node_modules", ".venv", "venv")]:
                    folders.remove(f)
                    to = tree / Path(at).relative_to(top) / f
                    if to.parent.is_dir() and not to.exists():
                        try:
                            to.symlink_to(Path(at) / f, target_is_directory=True)
                        except OSError:
                            pass
                folders[:] = [f for f in folders if f != ".git"]
            here = tree / inside

            def shows(commit):
                git("checkout", "-q", "--detach", "--force", commit, at=tree)
                return bug.shows(commit.encode(), a.test, here if here.is_dir() else tree)

            git("checkout", "-q", "--detach", "--force", a.bad, at=tree)
            bug.learn(a.test, here)
            if shows(git("rev-parse", a.good).stdout.strip()):
                sys.exit(f"error: the bug is already in {a.good}; name an older commit with --good")
            low, high = -1, len(commits) - 1  # low works, high fails
            while high - low > 1:
                middle = (low + high) // 2
                low, high = (low, middle) if shows(commits[middle]) else (middle, high)
        finally:
            git("worktree", "remove", "--force", str(tree))
            git("worktree", "prune")
    print(f"the first bad commit of {len(commits)}, found in {bug.tries} runs:\n")
    print(git("show", "--stat=100", "--format=%h  %cs  %an%n    %s%n", commits[high]).stdout.strip())
    print(f"\ngit show {commits[high][:10]} shows what it changed. Your folder is as it was.")


def which(a):
    path = Path(a.file)
    if not path.is_file():
        sys.exit(f"error: {path} does not exist")
    if "{}" not in a.test:
        sys.exit("error: write {} into --test where the items belong")
    items = [x.strip() for x in path.read_text(encoding="utf-8-sig", errors="replace").splitlines() if x.strip()]
    if "\ufffd" in "".join(items) or "\0" in "".join(items):
        sys.exit(f"error: {path} is not a text file in UTF-8 with one item on each line")
    if sum(map(len, items)) > 100_000:
        sys.exit("error: these items are too long for one command")
    bug, command = Bug(a), lambda some: a.test.replace("{}", " ".join(some))
    bug.learn(command(items))
    found = smallest(items, lambda some: bug.shows("\n".join(some).encode(), command(some)))
    if not found:
        print(f"it fails without any of the {len(items)} items: the bug is somewhere else")
        sys.exit(1)
    print(f"{len(found)} of {len(items)} items {'are' if len(found) > 1 else 'is'} enough to cause it, found in {bug.tries} runs:")
    for x in found:
        print(f"  {x}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="what", required=True)
    for name, text in (("repeat", "how often it fails"), ("shrink", "the smallest file that still fails"), ("first", "the first commit with the bug"), ("which", "the items that cause it, one per line in a file")):
        q = s.add_parser(name, help=text)
        if name in ("shrink", "which"):
            q.add_argument("file")
        q.add_argument("--test", required=True, help="the command that fails with the bug")
        q.add_argument("--says", help="only failures with this text count")
        q.add_argument("--hangs", type=float, metavar="SECONDS", help="the bug is that it never ends")
        q.add_argument("--tries", type=int, default=3000, help=argparse.SUPPRESS if name == "repeat" else "how many runs at most (default 3000)")
        if name == "repeat":
            q.add_argument("--times", type=int, default=30)
            q.add_argument("--jobs", type=int, default=1, help="how many at the same time")
        if name == "shrink":
            q.add_argument("--out", help="the new file; default: name.small.ending")
        if name == "first":
            q.add_argument("--good", required=True, help="a commit, tag or branch without the bug")
            q.add_argument("--bad", default="HEAD")
    a = p.parse_args()
    {"repeat": repeat, "shrink": shrink, "first": first, "which": which}[a.what](a)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
