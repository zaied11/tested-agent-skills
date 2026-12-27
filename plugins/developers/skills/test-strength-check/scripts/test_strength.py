#!/usr/bin/env python3
"""Find out whether tests would notice a bug: put small bugs into a copy of the code, one at a time, and run the tests.

  python test_strength.py PROJECT --code src/cart.py --test "python -m pytest -q tests/test_cart.py"
  python test_strength.py PROJECT --changed main --test "npm test"      only lines that differ from the branch main

Your files are never changed. Works with Python, JavaScript, TypeScript, Java, Kotlin, C#, Go, Rust, PHP, Dart, Swift, Ruby, C and C++.
"""
import argparse
import ast
import io
import os
import random
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import tokenize
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from queue import Queue

C_LIKE = {".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts", ".java", ".kt", ".kts", ".cs", ".go", ".rs", ".php", ".dart", ".swift", ".c", ".h", ".cc", ".cpp", ".hpp", ".scala", ".vue", ".svelte"}
HASH = {".rb"}
LEAVE = {".git", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".tox", ".next", ".nuxt", ".turbo", "coverage", ".gradle", "DerivedData"}
LINK = {"node_modules", ".venv", "venv", "env", "vendor", "Pods", ".dart_tool", "target", "bower_components"}
SWAP = {"<": "<=", "<=": "<", ">": ">=", ">=": ">", "==": "!=", "!=": "==", "===": "!==", "!==": "===", "&&": "||", "||": "&&", "and": "or", "or": "and", "+": "-", "-": "+", "*": "/", "/": "*", "//": "/", "%": "*",
        "+=": "-=", "-=": "+=", "*=": "/=", "/=": "*=", "++": "--", "--": "++", "True": "False", "False": "True", "true": "false", "false": "true", "break": "continue", "is": "is not", "in": "not in", "??": "&&"}
WHY = [({"<", "<=", ">", ">="}, "no test uses the exact limit"), ({"==", "!=", "===", "!==", "is", "in"}, "no test depends on this comparison"), ({"&&", "||", "and", "or", "??"}, "no test has only one of the two conditions true"),
       ({"+", "-", "*", "/", "//", "%", "+=", "-=", "*=", "/=", "++", "--"}, "no test checks the result of this calculation"), ({"True", "False", "true", "false"}, "no test notices this switch"), ({"break"}, "no test needs the loop to stop here")]
TEST = re.compile(r"(^|/)(tests?|__tests__|spec|specs|testing|e2e|fixtures|mocks?|__mocks__)/|(^|/)(test_[^/]*|conftest|[^/]*(_test|\.test|\.spec|_spec|Tests?|Spec))\.\w+$")


class Bug:
    def __init__(self, file, start, end, new, line, what, why, scope):
        self.file, self.start, self.end, self.new, self.line, self.what, self.why, self.scope = file, start, end, new, line, what, why, scope


def reason(sign):
    return next((w for signs, w in WHY if sign in signs), "")


def in_python(name, text):
    """Possible small bugs in Python code."""
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return []
    starts = [0]
    for line in text.encode("utf-8").splitlines(keepends=True):
        starts.append(starts[-1] + len(line))
    raw = text.encode("utf-8")
    at = lambda line, column: len(raw[:starts[line - 1] + column].decode("utf-8", "replace"))  # ast counts bytes
    out, spans, skip = [], [], set()
    for x in ast.walk(tree):
        if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)):
            spans.append((x.lineno, x.end_lineno, x.name))
            body = x.body[1:] if len(x.body) > 1 and isinstance(x.body[0], ast.Expr) and isinstance(getattr(x.body[0], "value", None), ast.Constant) else x.body
            first = body[0]
            if first.lineno > x.lineno:
                here = at(first.lineno, first.col_offset)
                out.append(Bug(name, here, here, "raise RuntimeError('a bug on purpose'); " if not isinstance(first, (ast.If, ast.For, ast.While, ast.With, ast.Try, ast.FunctionDef, ast.ClassDef, ast.AsyncFor, ast.AsyncWith, ast.AsyncFunctionDef)) and not getattr(first, "decorator_list", None)
                               else "raise RuntimeError('a bug on purpose')\n" + " " * first.col_offset, x.lineno, "call", x.name, x.name))
            for a in [*x.args.args, *x.args.kwonlyargs, *x.args.posonlyargs]:
                if a.annotation is not None:
                    skip |= set(range(at(a.annotation.lineno, a.annotation.col_offset), at(a.annotation.end_lineno, a.annotation.end_col_offset)))
            if x.returns is not None:
                skip |= set(range(at(x.returns.lineno, x.returns.col_offset), at(x.returns.end_lineno, x.returns.end_col_offset)))
        elif isinstance(x, ast.AnnAssign):
            skip |= set(range(at(x.annotation.lineno, x.annotation.col_offset), at(x.annotation.end_lineno, x.annotation.end_col_offset)))
        elif isinstance(x, ast.Return) and x.value is not None and not (isinstance(x.value, ast.Constant) and x.value.value is None):
            out.append(Bug(name, at(x.value.lineno, x.value.col_offset), at(x.value.end_lineno, x.value.end_col_offset), "None", x.lineno, "returns nothing", "no test looks at what comes back", ""))
        elif isinstance(x, ast.Expr) and isinstance(x.value, ast.Call) and not re.match(r"(log\w*|logger|logging|print|warnings)\b", ast.get_source_segment(text, x.value) or ""):
            out.append(Bug(name, at(x.lineno, x.col_offset), at(x.end_lineno, x.end_col_offset), "pass", x.lineno, "leaves out this call", "no test notices when this call is missing", ""))
        elif isinstance(x, (ast.If, ast.While)) and isinstance(x.test, (ast.Name, ast.Call, ast.Attribute)):
            a, b = at(x.test.lineno, x.test.col_offset), at(x.test.end_lineno, x.test.end_col_offset)
            out.append(Bug(name, a, b, f"not ({text[a:b]})", x.lineno, "turns the condition around", "no test depends on this condition", ""))
    offsets = [0]
    for line in text.splitlines(keepends=True):
        offsets.append(offsets[-1] + len(line))
    before, main = None, next((x.lineno for x in tree.body if isinstance(x, ast.If) and "__name__" in ast.dump(x.test)), 1 << 30)
    try:
        for t in tokenize.generate_tokens(io.StringIO(text).readline):
            start = offsets[t.start[0] - 1] + t.start[1]
            if t.start[0] >= main or start in skip or t.type not in (tokenize.OP, tokenize.NAME, tokenize.NUMBER):
                before = t
                continue
            new = None
            if t.type == tokenize.NUMBER and re.fullmatch(r"\d+(\.\d+)?", t.string):
                new = str(int(t.string) + 1) if "." not in t.string else str(float(t.string) + 1)
            elif t.string in SWAP and t.type != tokenize.NUMBER:
                unary = t.string in "+-*" and (before is None or before.type not in (tokenize.NAME, tokenize.NUMBER, tokenize.STRING) and before.string not in ")]}" or before.string in ("return", "in", "and", "or", "not", "if", "else", "lambda", "yield", "print", "import"))
                loop = t.string == "in" and re.search(r"\bfor\b[^:]*$", t.line[:t.start[1]]) or t.string == "in" and before is not None and before.string == "not" or t.string == "is" and re.match(r"\s*not\b", t.line[t.end[1]:]) or t.string == "/" and re.match(r"\s*[,)]", t.line[t.end[1]:])
                new = None if unary or loop else SWAP[t.string]
            elif t.string == "not" and t.type == tokenize.NAME and not re.match(r"\s*in\b", t.line[t.end[1]:]) and (before is None or before.string != "is"):
                new = ""
            if new is not None:
                what = "" if t.string != "not" else "leaves out not"
                out.append(Bug(name, start, start + len(t.string), new, t.start[0], what, reason(t.string) or ("no test depends on this number" if t.type == tokenize.NUMBER else "no test depends on this condition"), ""))
            before = t
    except (tokenize.TokenError, IndentationError):
        pass
    for b in out:
        b.scope = b.scope or next((n for a, z, n in sorted(spans, key=lambda s: s[1] - s[0]) if a <= b.line <= z), "")
    return out


LEXER = re.compile(r"""(?P<skip>//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`|(?<=[=(,:\[!&|?{};\n])\s*/(?![/*])(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n])+/[a-z]*|<!--.*?-->|^\s*(?:import|package|using|\#include|\#define|\#if\w*|use|namespace|@\w+)\b[^\n]*)"""
                   r"""|(?P<number>(?<![\w.$#])\d+(?:\.\d+)?(?![\w.]))|(?P<word>\b(?:true|false|break)\b)|(?P<sign>===|!==|==|!=|<=|>=|=>|->|<<|>>|&&|\|\||\?\?|\+\+|--|\+=|-=|\*=|/=|[<>+\-*/%])""", re.S | re.M)
RUBY = re.compile(LEXER.pattern.replace("//[^\\n]*|/\\*.*?\\*/|", "\\#[^\\n{]*|"), re.S | re.M)
FUNCTION = re.compile(r"(?:\bfunction\b\s*\*?\s*(\w*)\s*(?:<[^>]*>)?\([^)]*\)[^{;=]*|\b(?:const|let|var)\s+(\w+)\s*(?::[^=]+)?=\s*(?:async\s*)?(?:\([^)]*\)|\w+)\s*(?::[^=>{]+)?=>\s*|^\s*(?:(?:public|private|protected|static|async|override|get|set|readonly)\s+)*(\w+)\s*\([^)]*\)\s*(?::\s*[^{;=]+)?)\{", re.M)


def in_others(name, text, end):
    """Possible small bugs in languages with braces, and in Ruby."""
    out, script = [], end in (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts")
    line_of = lambda i: text.count("\n", 0, i) + 1
    if script:
        for m in FUNCTION.finditer(text):
            called = m[1] or m[2] or m[3] or ""
            if called in ("if", "for", "while", "switch", "catch", "with", "return", "constructor", "function") or not called:
                continue
            out.append(Bug(name, m.end(), m.end(), " throw new Error('a bug on purpose');", line_of(m.start() + len(m[0]) - len(m[0].lstrip())), "call", called, called))
        for m in re.finditer(r"\breturn[ \t]+([^;\n{}]+);", text):
            if m[1].strip() not in ("null", "undefined", "true", "false"):
                out.append(Bug(name, m.start(1), m.end(1), "undefined", line_of(m.start()), "returns nothing", "no test looks at what comes back", ""))
    for m in (RUBY if end in HASH else LEXER).finditer(text):
        if m["skip"]:
            continue
        sign, new = m[0], None
        around = text[m.start() - 1:m.start()] + text[m.end():m.end() + 1]
        if m["number"]:
            new = str(int(sign) + 1) if "." not in sign else str(float(sign) + 1)
        elif sign in SWAP and (len(sign) > 1 or not around.strip()):  # a < b, but not List<int> or -1
            left = text[max(0, m.start() - 12):m.start()].rstrip()[-7:]
            if sign == "+" and (left[-1:] in ("\"", "'", "`") or text[m.end():m.end() + 12].lstrip()[:1] in ("\"", "'", "`")):
                continue  # texts are put together
            if len(sign) > 1 or left and (left[-1].isalnum() or left[-1] in "_)]\"'`") and not re.search(r"\b(return|case|extends|super)$", left):
                new = SWAP[sign] if not (sign == "break" and re.search(r"\b(case|default)\b", text[max(0, m.start() - 400):m.start()])) else None
        if new is not None:
            out.append(Bug(name, m.start(), m.end(), new, line_of(m.start()), "", reason(sign) or "no test depends on this number", ""))
    return out


def copy(project, target):
    """A copy to work in. Folders with installed packages are only linked."""
    for at, folders, files in os.walk(project):
        here = Path(at)
        to = target / here.relative_to(project)
        to.mkdir(parents=True, exist_ok=True)
        for f in list(folders):
            if f in LEAVE:
                folders.remove(f)
            elif f in LINK:
                folders.remove(f)
                try:
                    (to / f).symlink_to(here / f, target_is_directory=True)
                except OSError:
                    shutil.copytree(here / f, to / f, symlinks=True)
        for f in files:
            if (here / f).is_file():
                shutil.copy2(here / f, to / f)


def start(command, at, seconds):
    """(result, output): ok, failed or slow."""
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "CI": "1", "FORCE_COLOR": "0"}
    more = {"start_new_session": True} if os.name != "nt" else {}
    p = subprocess.Popen(command, shell=True, cwd=at, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=env, **more)
    try:
        out = p.communicate(timeout=seconds)[0]
        return ("ok" if p.returncode == 0 else "failed"), out.decode("utf-8", "replace")
    except subprocess.TimeoutExpired:
        if os.name != "nt":
            os.killpg(p.pid, signal.SIGKILL)
        else:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        p.communicate()
        return "slow", ""


def changed_lines(project, base):
    r = subprocess.run(["git", "-C", str(project), "diff", "--unified=0", "--no-color", base, "--", "."], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"error: git cannot compare with {base}: {r.stderr.strip()[:200]}")
    out, name = defaultdict(set), None
    for line in r.stdout.splitlines():
        if line.startswith("+++ "):
            name = line[6:] if line.startswith("+++ b/") else None
        m = re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", line)
        if m and name:
            out[name] |= set(range(int(m[1]), int(m[1]) + int(m[2] or 1)))
    top = subprocess.run(["git", "-C", str(project), "rev-parse", "--show-prefix"], capture_output=True, text=True).stdout.strip()
    return {n[len(top):]: s for n, s in out.items() if n.startswith(top)}


def hollow(project, files):
    """Tests that cannot fail, by reading them."""
    out = []
    for name in files:
        text = (project / name).read_text(encoding="utf-8", errors="replace")
        if name.endswith(".py"):
            try:
                tree = ast.parse(text)
            except (SyntaxError, ValueError):
                continue
            for x in ast.walk(tree):
                if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)) and x.name.startswith("test"):
                    body = ast.unparse(x) if hasattr(ast, "unparse") else ast.get_source_segment(text, x) or ""
                    if not re.search(r"\bassert|raises|warns|\.fail\(|\bcheck|\bverify|\bexpect|benchmark", body.split("\n", 1)[-1], re.I):
                        out.append(f"{name}:{x.lineno} {x.name} never checks anything")
                    elif re.search(r"^\s*assert True\s*$", body, re.M) and body.count("assert") == 1:
                        out.append(f"{name}:{x.lineno} {x.name} only says assert True")
        else:
            for m in re.finditer(r"\b(?:it|test)\s*\(\s*(['\"`])(.*?)\1\s*,\s*(?:async\s*)?(?:\([^)]*\)|\w+)\s*=>\s*\{(.*?)\n\s*\}\s*\)", text, re.S):
                if not re.search(r"\b(expect|assert|should|t\.\w+|throws|rejects|verify|check)\b", m[3]):
                    out.append(f"{name}:{text.count(chr(10), 0, m.start()) + 1} \"{m[2][:60]}\" never checks anything")
            for m in re.finditer(r"expect\((true|1)\)\.to(Be|Equal)\(\1\)", text):
                out.append(f"{name}:{text.count(chr(10), 0, m.start()) + 1} {m[0]} is always true")
        for m in re.finditer(r"@(?:pytest\.mark|unittest)\.skip\b|\b(?:it|test|describe)\.(?:skip|only)\b|\bx(?:it|describe)\(|\b(?:it|test)\.todo\b|@Disabled\b|@Ignore\b|\bt\.Skip\(", text):
            out.append(f"{name}:{text.count(chr(10), 0, m.start()) + 1} {m[0].rstrip('(')}: " + ("all other tests of the file are left out" if "only" in m[0] else "this test does not run"))
    return out


def choose(bugs, limit):
    """First whether each function is called at all, then one bug for every line, then more."""
    rng = random.Random(7)
    calls = [b for b in bugs if b.what == "call"]
    by_line = defaultdict(list)
    for b in bugs:
        if b.what != "call":
            by_line[b.file, b.line].append(b)
    rest, rounds = [], [rng.sample(v, len(v)) for v in by_line.values()]
    rng.shuffle(rounds)
    while any(rounds):
        rest += [r.pop() for r in rounds if r]
    return calls[:limit], rest[:limit]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("project", type=Path)
    p.add_argument("--test", required=True, help="the command that runs the tests, as short as possible")
    p.add_argument("--code", action="append", default=[], help="a file, folder or pattern; can be used several times")
    p.add_argument("--changed", metavar="BRANCH", help="only lines that differ from this branch or commit")
    p.add_argument("--limit", type=int, default=60, help="how many bugs to try at most (default 60)")
    p.add_argument("--jobs", type=int, default=max(1, min(4, (os.cpu_count() or 2) // 2)), help="how many at the same time")
    a = p.parse_args()
    project = a.project.resolve()
    if not project.is_dir():
        sys.exit(f"error: {a.project} is not a folder")
    if not a.code and not a.changed:
        sys.exit("error: name the code with --code, or use --changed")
    lines = changed_lines(project, a.changed) if a.changed else None
    everything = [f for f in project.rglob("*") if f.is_file() and not (LEAVE | LINK | {"dist", "build"}) & set(f.relative_to(project).parts)]
    names = {f.relative_to(project).as_posix(): f for f in everything if f.suffix in C_LIKE | HASH | {".py"}}
    wanted = {n for n in names for c in a.code if n == c.strip("./") or n.startswith(c.strip("./").rstrip("/") + "/") or f"/{c}/" == "/./" or Path(n).match(c)} if a.code else set(names)
    code = sorted(n for n in wanted if not TEST.search(n) and (lines is None or n in lines))
    if not code:
        sys.exit("error: no code found there" + (" among the changed lines" if lines is not None else ""))
    bugs = []
    for n in code:
        text = names[n].read_bytes().decode("utf-8", "replace")
        found = in_python(n, text) if n.endswith(".py") else in_others(n, text, names[n].suffix)
        bugs += [b for b in found if lines is None or b.line in lines[n]]
    calls, small = choose(bugs, a.limit)
    if not calls and not small:
        sys.exit("error: there is nothing in this code that could be changed")
    with tempfile.TemporaryDirectory(prefix="strength-") as d:
        places, waiting = [Path(d) / str(i) for i in range(a.jobs)], Queue()
        for i in places:
            copy(project, i)
            waiting.put(i)
        t = time.time()
        result, out = start(a.test, places[0], 900)
        base = time.time() - t
        if result != "ok":
            sys.exit("error: the tests do not pass in a fresh copy, without any change:\n" + "\n".join(out.strip().splitlines()[-15:]) + "\nCorrect that first, or name another command with --test.")
        limit, clock = max(10.0, base * 5), [time.time() + 5]
        print(f"tests pass and take {base:.1f} seconds; trying up to {len(calls) + len(small)} bugs in {len(code)} file{'s' * (len(code) != 1)}", flush=True)

        def attempt(b):
            at = waiting.get()
            f = at / b.file
            old = f.read_bytes()
            try:
                text = old.decode("utf-8", "replace")
                f.write_bytes((text[:b.start] + b.new + text[b.end:]).encode("utf-8"))
                clock[0] += 2  # a new time for every version, so that no stored translation of the old code is used
                os.utime(f, (clock[0], clock[0]))
                return b, start(a.test, at, limit)[0]
            finally:
                f.write_bytes(old)
                clock[0] += 2
                os.utime(f, (clock[0], clock[0]))
                waiting.put(at)

        with ThreadPoolExecutor(a.jobs) as pool:
            never = {(b.file, b.why): b.line for b, r in pool.map(attempt, calls) if r == "ok"}
            small = [b for b in small if (b.file, b.scope) not in never]
            tried = list(pool.map(attempt, small))
    sources = {n: names[n].read_text(encoding="utf-8", errors="replace") for n in code}
    lived = sorted((b for b, r in tried if r == "ok"), key=lambda b: (b.file, b.line))
    for (f, name), line in sorted(never.items(), key=lambda x: (x[0][0], x[1])):
        print(f"\n{f}:{line}  {name}() is never called by the tests")
    shown = None
    for b in lived:
        text = sources[b.file]
        first, last = text.rfind("\n", 0, b.start) + 1, text.find("\n", b.start)
        cut = lambda s, n: (" ".join(s.split())[:n] + "…" * (len(" ".join(s.split())) > n)) or "nothing"
        if shown != (b.file, b.line):
            print(f"\n{b.file}:{b.line}  {cut(text[first:last if last > 0 else len(text)], 120)}")
        shown = b.file, b.line
        print(f"    {cut(text[b.start:b.end], 34) + ' → ' + cut(b.new, 34):40}  {b.why}")
    total, dead = len(tried), sum(r != "ok" for _, r in tried)
    empty = hollow(project, sorted(n for n in names if TEST.search(n)))
    if empty:
        print("\ntests that cannot find anything:")
        for x in empty[:20]:
            print(f"  {x}")
    if total:
        print(f"\nThe tests noticed {dead} of {total} bugs ({100 * dead // total}%)" + (f", and {len(never)} function{'s are' if len(never) != 1 else ' is'} never called" if never else "") + ".")
    else:
        print(f"\nNone of the {len(never)} functions is called by the tests.")
    if len(bugs) > len(calls) + len(small) and a.limit < len(bugs):
        print(f"There are {len(bugs)} places for a bug; --limit tries more of them.")
    sys.exit(1 if lived or never or empty else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
