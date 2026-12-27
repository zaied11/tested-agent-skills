#!/usr/bin/env python3
"""Read a change before it is committed or merged and name what it did quietly: weaker tests, removed code that is still used, swallowed errors, secrets.

  python change_check.py PROJECT                   what is not committed yet, or the last commit when everything is
  python change_check.py PROJECT --against main    everything since this branch left main
"""
import argparse
import ast
import difflib
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

CODE = {".py", ".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts", ".vue", ".svelte", ".go", ".rs", ".java", ".kt", ".kts", ".cs", ".php", ".rb", ".dart", ".swift", ".scala", ".c", ".h", ".cc", ".cpp", ".hpp", ".sh", ".sql", ".ex", ".exs"}
FAMILY = [{".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts", ".vue", ".svelte"}, {".c", ".h", ".cc", ".cpp", ".hpp"}, {".java", ".kt", ".kts", ".scala"}]
TEST = re.compile(r"(^|/)(tests?|__tests__|specs?|e2e|testing|integration[-_]tests?)/|(^|/)(test_[^/]*|conftest|[^/]*(_test|\.test|\.spec|_spec|Tests?|Spec))\.\w+$")
MADE = re.compile(r"(^|/)(package-lock\.json|pnpm-lock\.yaml|yarn\.lock|bun\.lockb?|poetry\.lock|uv\.lock|Cargo\.lock|composer\.lock|Gemfile\.lock|go\.sum|pubspec\.lock|Podfile\.lock)$|\.(min\.(js|css)|map|snap|pb\.go|g\.dart|freezed\.dart)$|(^|/)(dist|build|vendor|node_modules|generated|__generated__|\.next|coverage)/")
LOCKS = {"package.json": ("package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lock", "bun.lockb"), "pyproject.toml": ("poetry.lock", "uv.lock", "pdm.lock"), "Cargo.toml": ("Cargo.lock",), "composer.json": ("composer.lock",), "Gemfile": ("Gemfile.lock",),
         "go.mod": ("go.sum",), "pubspec.yaml": ("pubspec.lock",), "Podfile": ("Podfile.lock",)}
KIND = r"^\s*(?:export\s+)?(?:default\s+)?(?:abstract\s+|final\s+|public\s+|internal\s+|sealed\s+|data\s+|pub(?:\([^)]*\))?\s+)*(?:class|interface|enum|struct|trait|record|protocol)\s+(\w+)"
DEFINES = [(ends, [re.compile(p, re.M) for p in patterns]) for ends, patterns in (  # how each language gives a name to a piece of code
    ({".py"}, (r"^\s*(?:async\s+)?def\s+(\w+)\s*\(", r"^\s*class\s+(\w+)", r"^([A-Z][A-Z0-9_]{3,})\s*(?::[^=]+)?=(?!=)")), ({".rb", ".ex", ".exs"}, (r"^\s*defp?\s+(?:self\.)?(\w+)", r"^\s*(?:class|module|defmodule)\s+([\w.]+)")),
    (FAMILY[0], (KIND, r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?function\s*\*?\s+(\w+)", r"^(?:export\s+)?(?:const|let|var)\s+(\w+)\s*(?::[^=]+)?=", r"^(?:export\s+)?type\s+(\w+)\s*(?:<[^>]*>)?\s*=")),
    ({".go"}, (r"^func\s+(?:\([^)]*\)\s*)?(\w+)\s*[\[(]", r"^type\s+(\w+)\s+(?:struct|interface)")), ({".rs"}, (KIND, r"^\s*(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?(?:unsafe\s+)?fn\s+(\w+)")),
    ({".php"}, (KIND, r"^\s*(?:(?:public|protected|private|static|final|abstract)\s+)*function\s+(\w+)")), ({".kt", ".kts", ".swift", ".scala"}, (KIND, r"^\s*(?:\w+\s+)*(?:fun|func|def)\s+(?:<[^>]*>\s*)?(\w+)\s*[(<]")),
    ({".java", ".cs", ".dart"}, (KIND, r"^\s*(?:(?:public|protected|internal|private|static|final|override|virtual|async|abstract)\s+)+[\w<>\[\],?.]+\s+(\w+)\s*\([^;]*$")))]
CHECKS = re.compile(r"\bassert\w*\b|\bexpect\s*\(|\bshould(_not)?\b|\.should\b|\brequire\.(?:NoError|Equal|True|Error)|\bt\.(?:Error|Fatal|Errorf|Fatalf)\b|\braises\b|\bverify\s*\(|\btoThrow|\bEXPECT_|\bASSERT_|\bXCTAssert")
SECRET = [(re.compile(p), w) for p, w in ((r"\bsk-(?:ant-|proj-|live_|test_)?[A-Za-z0-9_-]{24,}", "a key of an AI or payment service"), (r"\bsk_live_[A-Za-z0-9]{16,}|\brk_live_\w{16,}", "a live key of Stripe"), (r"\bgh[pousr]_[A-Za-z0-9]{30,}|\bgithub_pat_\w{40,}", "a token of GitHub"), (r"\bAKIA[0-9A-Z]{16}\b", "a key of AWS"),
          (r"\bAIza[\w-]{35}\b", "a key of Google"), (r"\bxox[abprs]-[\w-]{20,}", "a token of Slack"), (r"\bglpat-[\w-]{20}\b", "a token of GitLab"), (r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----", "a private key"),
          (r"\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis|amqp)://[^\s:/@'\"]+:(?!\$|<|\{|password|pass|secret|xxx|\*)[^\s@'\"<>{}$]{5,}@(?!localhost|127\.|db\b|postgres\b|redis\b|mongo\b)[^\s'\"]+", "a password in the address of a database"),
          (r"(?i)\b(?:password|passwd|secret|api_?key|access_?token|auth_?token)\b[\"']?\s*[:=]\s*[\"'](?!\$|<|\{|your|example|changeme|test|dummy|fake|xxx|placeholder|process\.|env)[A-Za-z0-9+/_=.-]{16,}[\"']", "a password or key"))]
LEFT = [(re.compile(p), w) for p, w in ((r"^\s*debugger\s*;?\s*$|\bbinding\.pry\b|\bbyebug\b|\bpdb\.set_trace\(|^\s*breakpoint\(\)|\bipdb\b|\bvar_dump\(|\bdd\(|\bdbg!\(", "stops or prints for debugging"), (r"\bconsole\.(?:log|debug|dir)\(", "console.log"),
        (r"^\s*print\((?:f?[\"'](?:here|debug|test|xxx|---|===|>>>)|.*\b(?:type|repr|vars|dir)\()", "a print for debugging"), (r"/Users/[a-z][\w.-]+/|/home/(?!user\b|runner\b|ubuntu\b|node\b|app\b)[a-z][\w.-]+/|C:\\\\?Users\\\\?\w+", "a folder of one computer"))]
QUIET = [(re.compile(p), w) for p, w in ((r"@ts-(?:ignore|nocheck)|#\s*type:\s*ignore|\bas any\b|#\s*pyright:\s*ignore|@SuppressWarnings|#\[allow\(|//\s*nolint|#pragma warning disable|@Suppress\(", "switches off the check of types or warnings"), (r"eslint-disable|#\s*noqa|biome-ignore|#\s*pylint:\s*disable|rubocop:disable|//\s*ignore:|prettier-ignore", "switches off the linter"),
         (r"istanbul ignore|c8 ignore|v8 ignore|pragma:\s*no cover", "takes code out of the coverage"), (r"\bverify\s*=\s*False\b|rejectUnauthorized:\s*false|InsecureSkipVerify:\s*true|NODE_TLS_REJECT_UNAUTHORIZED", "no longer checks who it talks to"), (r"continue-on-error:\s*true|\|\|\s*true\s*$|\bset \+e\b|--no-verify\b", "lets a failing step pass"),
         (r"NODE_ENV\s*===?\s*[\"']test|\bif\s+.*\b(?:PYTEST_CURRENT_TEST|is_?test(?:ing)?|under_?test)\b", "behaves differently when it is tested"))]
LOOSER = re.compile(r"[\"']?(strict\w*|noImplicit\w+|strictNullChecks|noUnused\w+|disallow_untyped_defs|warn_unused_ignores|fail_under|branches|functions|lines|statements|threshold|cov-fail-under|max-warnings)[\"']?\s*[:=]\s*[\"']?(true|false|on|off|\d+)", re.I)
VALUE = re.compile(r"\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'|`[^`]*`|(?<![\w.])-?\d+(?:\.\d+)?|\b(?:true|false|True|False|None|null|undefined)\b")


def family(end):
    return next((f for f in FAMILY if end in f), {end})


class Change:
    """One changed file: its lines before and after, and which of them are new or gone."""

    def __init__(self, name, before, old, new, parts=None):
        self.name, self.before, self.old, self.new = name, before, old, new
        self.end, self.test = Path(name).suffix.lower(), bool(TEST.search(name))
        self.added, self.gone, self.pairs = [], [], []
        if parts is None:  # a new file that git does not know yet, or one that is gone
            parts = [(1, (old or "").splitlines(), 1, (new or "").splitlines())]
        for first, minus, start, plus in parts:
            self.gone += [(first + i, x) for i, x in enumerate(minus)]
            self.added += [(start + i, x) for i, x in enumerate(plus)]
            if minus and plus:
                self.pairs += self.match(minus, plus, start - 1)

    @staticmethod
    def match(a, b, first):
        """Old and new form of the same line."""
        if len(a) * len(b) > 6000:
            return []
        alike = sorted(((difflib.SequenceMatcher(None, x.strip(), y.strip()).ratio(), i, j) for i, x in enumerate(a) for j, y in enumerate(b)), key=lambda t: (-t[0], abs(t[1] - t[2])))
        out, left, right = [], set(range(len(a))), set(range(len(b)))
        for ratio, i, j in alike:
            if ratio <= 0.6:
                break
            if i in left and j in right:
                left.discard(i)
                right.discard(j)
                out.append((a[i], b[j], first + j + 1))
        return out


def hunks(text):
    """{file: [(first line before, lines gone, first line now, new lines)]} of a diff without context."""
    out, name, now = {}, None, None
    for line in text.split("\n"):
        if line.startswith("diff --git "):
            name = now = None
        elif now is None and line.startswith(("--- ", "+++ ")):
            if line[4:].rstrip("\t") != "/dev/null":
                name = line[6:].rstrip("\t")
        elif line.startswith("@@ "):
            m = re.match(r"@@ -(\d+)(?:,\d+)? \+(\d+)", line)
            now = (int(m[1]), [], int(m[2]), [])
            out.setdefault(name, []).append(now)
        elif now and line[:1] == "-":
            now[1].append(line[1:].rstrip("\r"))
        elif now and line[:1] == "+":
            now[3].append(line[1:].rstrip("\r"))
    return out


def brought_in(text, end):
    """Names that a file gets from somewhere: imports, parameters, and everything it gives a value."""
    if end == ".py":
        try:
            tree = ast.parse(text)
        except (SyntaxError, ValueError):
            return None
        out = set()
        for x in ast.walk(tree):
            if isinstance(x, (ast.Import, ast.ImportFrom)):
                out |= {(q.asname or q.name).split(".")[0] for q in x.names}
            elif isinstance(x, ast.arg):
                out.add(x.arg)
            elif isinstance(x, ast.Name) and not isinstance(x.ctx, ast.Load):
                out.add(x.id)
            elif isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                out.add(x.name)
            elif isinstance(x, ast.ExceptHandler) and x.name:
                out.add(x.name)
        return out
    parts = re.findall(r"\bimport\s+[^;'\"]*?\bfrom\b|\b(?:const|let|var)\s*[\[{][^=]*[\]}]\s*=|\b(?:const|let|var|function|class|type|interface|enum|func|fn|import|use|using)\s+\w+|\([^()]*\)\s*(?::[^={]+)?(?:=>|\{)|\b\w+\s*=>", text)
    return set(re.findall(r"\w+", " ".join(parts)))


def leads_to(line, target):
    """Whether an import names the module that this file is."""
    stem = Path(target).stem
    folder = Path(target).parent.name
    where = re.findall(r"from\s+([\w.]+)\s+import|from\s+['\"]([^'\"]+)['\"]|require\(\s*['\"]([^'\"]+)['\"]", line)
    names = {re.split(r"[./\\]", re.sub(r"\.(js|ts|jsx|tsx|mjs|vue|svelte)$", "", next(filter(None, w))))[-1] for w in where}
    return stem in names or stem in ("index", "__init__") and folder in names


def defined(text, end):
    """{name: (line, how it is written)} of the functions, classes and constants in a text."""
    patterns = next((p for ends, p in DEFINES if end in ends), ())
    return {m[1]: (text.count("\n", 0, m.start(1)) + 1, m[0]) for p in patterns for m in p.finditer(text or "")}


def parameters(text, name):
    """How many parameters a function has, and how many of them have to be given."""
    m = re.search(rf"\b{re.escape(name)}\s*(?:<[^>(]*>)?\s*\(", text or "")
    if not m:
        return None
    depth, i = 1, m.end()
    while i < len(text) and depth:
        depth += {"(": 1, "[": 1, "{": 1, ")": -1, "]": -1, "}": -1}.get(text[i], 0)
        i += 1
    inside, parts, depth, now = text[m.end():i - 1], [], 0, ""
    for c in inside:
        depth += {"(": 1, "[": 1, "{": 1, "<": 1, ")": -1, "]": -1, "}": -1, ">": -1}.get(c, 0)
        if c == "," and depth <= 0:
            parts.append(now)
            now = ""
        else:
            now += c
    parts = [p.strip() for p in [*parts, now] if p.strip() and p.strip() not in ("self", "cls", "*", "/", "&self", "&mut self")]
    return len(parts), sum(not re.search(r"=|\?\s*:|^\*|^\.\.\.", p) for p in parts)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("project", type=Path)
    p.add_argument("--against", metavar="BRANCH", help="compare with this branch or commit")
    a = p.parse_args()

    def git(*w, raw=False):
        r = subprocess.run(["git", "-C", str(a.project), *w], capture_output=True)
        return r.returncode, r.stdout if raw else r.stdout.decode("utf-8", "replace")

    code, top = git("rev-parse", "--show-toplevel")
    if code:
        sys.exit(f"error: {a.project} is not a folder with git")
    top = Path(top.strip())
    a.project = top
    tree = None  # the working folder
    if a.against:
        code, base = git("merge-base", a.against, "HEAD")
        if code:
            sys.exit(f"error: git does not know {a.against}, or it has no common history with this branch")
        base = base.strip()
        title = f"since {a.against}"
    else:
        dirty = git("status", "--porcelain")[1].strip()
        base, title = "HEAD", "not committed yet"
        if not dirty:
            if git("rev-parse", "-q", "--verify", "HEAD~1")[0]:
                sys.exit("error: there is nothing to compare: no change, and only one commit")
            base, title = "HEAD~1", "the last commit: " + git("log", "-1", "--format=%h %s")[1].strip()
    names = {}
    for line in git("-c", "core.quotepath=off", "diff", "--name-status", "-M", base, "--")[1].splitlines():
        kind, *paths = line.split("\t")
        names[paths[-1]] = (kind[0], paths[0])
    for n in git("-c", "core.quotepath=off", "ls-files", "--others", "--exclude-standard")[1].splitlines():
        names.setdefault(n, ("A", n))
    if not names:
        print(f"{title}: nothing changed")
        sys.exit(0)

    def now(name):
        try:
            return (top / name).read_bytes()
        except OSError:
            return None

    said, changes = defaultdict(list), []
    parts = hunks(git("-c", "core.quotepath=off", "diff", "--unified=0", "-M", "--no-color", "--no-ext-diff", base, "--")[1])
    for n, (kind, before) in sorted(names.items()):
        new = None if kind == "D" else now(n)
        old = None if kind == "A" else git("show", f"{base}:{before}", raw=True)[1]
        if new is not None and (len(new) > 1_000_000 and (old is None or len(old) < 1_000_000)):
            said["LEFT OVER"].append((n, 0, f"a large file: {len(new) / 1e6:.1f} MB stay in the history for good"))
        if re.search(r"\.(orig|rej|bak|swp|tmp)$|(^|/)(\.DS_Store|Thumbs\.db|npm-debug\.log)$", n) and kind == "A":
            said["LEFT OVER"].append((n, 0, "does not belong into the project"))
        if re.search(r"(^|/)\.env(\.(local|production|development|staging))?$", n) and kind != "D":
            said["BROKEN"].append((n, 0, "a file with passwords and keys; take it out and add it to .gitignore"))
        if any(b"\0" in x[:4000] for x in (new or b"", old or b"")):
            continue
        c = Change(n, before, None if old is None else old.decode("utf-8", "replace"), None if new is None else new.decode("utf-8", "replace"), parts.get(n) if old is not None and new is not None else None)
        if old is not None and new is not None and n not in parts:
            c.added, c.gone, c.pairs = [], [], []  # only moved
        c.kind = kind
        changes.append(c)
    code_changes = [c for c in changes if c.end in CODE and not MADE.search(c.name)]
    # ---- broken for certain
    for c in changes:
        made = MADE.search(c.name)
        for i, line in c.added:
            if re.match(r"(<{7}|>{7}|\|{7}) \S", line) or line == "=======" and any(re.match(r"<{7} ", x) for _, x in c.added):
                said["BROKEN"].append((c.name, i, "a merge conflict that nobody solved"))
            if not made and len(line) < 2000:
                for pattern, what in SECRET:
                    m = pattern.search(line)
                    if m and not (c.test and (what in ("a password or key", "a private key") or "database" in what or re.search(r"test|fake|dummy|example|abc|123|xxx", m[0], re.I))):
                        said["BROKEN"].append((c.name, i, f"{what} ({m[0][:9]}…). It has to be changed, not only deleted, once it was pushed"))
                        break
        if c.new is not None and c.added:
            try:
                if c.end == ".json" and not re.search(r"tsconfig|jsconfig|\.vscode|\.jsonc", c.name) and not made:
                    json.loads(c.new)
                elif c.end == ".py":
                    ast.parse(c.new)
            except (ValueError, SyntaxError) as e:
                if c.old is None or not c.old.strip() or valid(c):
                    said["BROKEN"].append((c.name, getattr(e, "lineno", 0) or 0, f"cannot be read any more: {getattr(e, 'msg', e)}"))
    # ---- removed, but still used
    files = [n for n in git("-c", "core.quotepath=off", "ls-files", "--cached", "--others", "--exclude-standard")[1].splitlines() if Path(n).suffix.lower() in CODE | {".md", ".mdx"} and not MADE.search(n)]
    lost = {}
    for c in code_changes:
        if c.test or c.end in (".sql", ".sh"):
            continue
        was, stays = defined(c.old, c.end), defined(c.new, c.end)
        for name, (line, how) in was.items():
            if name not in stays and len(name) > 2 and not re.fullmatch(r"main|test|setup|run|init|get|set|new|self|this|default|index|props|data|options|result|value|args|constructor|render|toString|equals", name):
                lost[name] = c
    texts = {}
    if lost:
        words = re.compile(r"(?<![\w$])(" + "|".join(map(re.escape, sorted(lost, key=len, reverse=True))) + r")(?![\w$])") if len(lost) < 3000 else None
        uses, again = defaultdict(list), set()
        for n in files if words else ():
            raw = now(n)
            if raw is None or len(raw) > 1_500_000 or b"\0" in raw[:2000]:
                continue
            text = texts[n] = raw.decode("utf-8", "replace")
            for m in words.finditer(text):
                name, end = m[1], Path(n).suffix.lower()
                if end not in family(lost[name].end) | {".md", ".mdx"}:
                    continue
                at = text.rfind("\n", 0, m.start()) + 1
                uses[name].append((n, text.count("\n", 0, m.start()) + 1, text[at:(text + "\n").index("\n", m.end())], text[max(0, m.start() - 1):m.start()], text[m.end():m.end() + 1]))
        for name, places in uses.items():
            c, here = lost[name], []
            moved = brought_in(c.new or "", c.end)
            listed = c.end in (".py",) or c.end in FAMILY[0]  # languages where a file says what it takes from where
            for n in dict.fromkeys(p[0] for p in places if not p[0].endswith((".md", ".mdx"))):
                mine = [p for p in places if p[0] == n and not re.match(r"\s*(#|//|\*|/\*|--)", p[2])]
                if n == c.name:
                    if moved is not None and name not in moved:
                        here += [(n, i) for _, i, line, before, after in mine if before not in (".", "'", '"', "`", "-", "#") and after not in (":", "=", "'", '"', "-") and (listed or after == "(") and not re.search(rf"[\"'`][^\"'`]*\b{re.escape(name)}\b[^\"'`]*[\"'`]", line)]
                elif listed:
                    if moved is not None and name in moved:
                        continue  # it lives somewhere else now and is still handed on
                    flat = " ".join(texts[n].split("\n"))
                    for m in re.finditer(r"\bfrom\s+[\w.]+\s+import\s+(?:\([^)]*\)|[^\n;]+)|\bimport\s+(?:type\s+)?[^;'\"]*?\bfrom\s+['\"][^'\"]+['\"]|\b(?:const|let|var)\s*\{[^}]*\}\s*=\s*require\([^)]*\)", texts[n] if c.end == ".py" else flat):
                        if re.search(rf"(?<![\w$]){re.escape(name)}(?![\w$])", m[0]) and leads_to(m[0], c.before):
                            here += [(n, mine[0][1])] if mine else []
                            break
                elif len(name) > 4 and not any(name in defined(p[2], c.end) for p in places):
                    here += [(n, i) for _, i, line, before, after in mine if after == "(" and before not in (".", ">", ":")]
            if here:
                said["BROKEN"].append((c.name, 0, f"{name} was removed, but {len(here)} place{'s' * (len(here) != 1)} still use{'s' * (len(here) == 1)} it: " + ", ".join(f"{n}:{i}" for n, i in here[:4])))
            elif len(name) > 4 and not (moved and name in moved) and not any(name in defined(t, Path(n).suffix.lower()) for n, t in texts.items()):
                doc = next(((n, i) for n, i, line, *_ in places if n.endswith((".md", ".mdx")) and re.search(rf"`[^`]*\b{re.escape(name)}\b", line) and not re.search(r"change|history|release|migrat", n, re.I)), None)
                if doc:
                    said["FORGOTTEN"].append((c.name, 0, f"{name} was removed, but {doc[0]}:{doc[1]} still explains it"))
    for c in code_changes:
        if c.test or not c.old or not c.new:
            continue
        was, stays = defined(c.old, c.end), defined(c.new, c.end)
        for name in was.keys() & stays.keys():
            old, new = parameters(was[name][1] + c.old[c.old.find(was[name][1]) + len(was[name][1]):][:1500], name), parameters(stays[name][1] + c.new[c.new.find(stays[name][1]) + len(stays[name][1]):][:1500], name)
            if old and new and new[1] > old[0] and re.search(r"def |func|fn |=>|\(", stays[name][1]) and len(name) > 3:
                touched = {x.name: {i for i, _ in x.added} for x in changes}
                calls = []
                for n in files:
                    if Path(n).suffix.lower() in family(c.end) and n not in texts:
                        raw = now(n)
                        texts[n] = "" if raw is None or len(raw) > 1_500_000 else raw.decode("utf-8", "replace")
                    if Path(n).suffix.lower() in family(c.end):
                        for m in re.finditer(rf"(?<![\w.$]){re.escape(name)}\(", texts[n]):
                            i = texts[n].count("\n", 0, m.start()) + 1
                            line = texts[n].split("\n")[i - 1]
                            given = parameters(texts[n][m.start():m.start() + 3000], name)
                            if re.search(r"\b(def|function|func|fn|async)\s+" + re.escape(name), line) or not given or given[0] >= new[1] or re.search(r"^\s*(\*|\.\.\.)|[(,]\s*(\*\*?\w|\.\.\.)", texts[n][m.end() - 1:m.end() + 400].split(")")[0]):
                                continue
                            if i not in touched.get(n, ()):
                                calls.append(f"{n}:{i}")
                if calls:
                    said["BROKEN"].append((c.name, stays[name][0], f"{name} now needs {new[1]} values, before at most {old[0]}; {len(calls)} call{'s' * (len(calls) != 1)} did not change: {', '.join(calls[:4])}"))
    # ---- weaker than before
    for c in changes:
        if MADE.search(c.name):
            continue
        if c.test and c.end in CODE:
            if c.kind == "D":
                said["WEAKER"].append((c.name, 0, f"a file with {len(CHECKS.findall(c.old or ''))} checks was deleted"))
                continue
            minus, plus = sum(len(CHECKS.findall(x)) for _, x in c.gone), sum(len(CHECKS.findall(x)) for _, x in c.added)
            if minus > plus:
                said["WEAKER"].append((c.name, 0, f"{minus - plus} check{'s' * (minus - plus != 1)} fewer than before"))
            for i, line in c.added:
                m = re.search(r"@(?:pytest\.mark|unittest)\.(?:skip|xfail)\w*|\b(?:it|test|describe)\.(?:skip|only|todo|fixme)\b|\bx(?:it|describe|test)\(|\bfit\(|\bfdescribe\(|@Disabled\b|@Ignore\b|\bt\.Skip\w*\(|#\[ignore\]|\bpytest\.skip\(", line)
                if m:
                    said["WEAKER"].append((c.name, i, f"{m[0].rstrip('(')}: " + ("only this test runs, all others are left out" if re.search("only|^f", m[0]) else "this test does not run any more")))
                if re.search(r"\bassert True\b|expect\((true|1)\)\.to(Be|Equal)\(\1\)|assertTrue\(true\)", line, re.I):
                    said["WEAKER"].append((c.name, i, "a check that is always true"))
            if any(not x.test for x in code_changes):
                for old, new, i in c.pairs:
                    if CHECKS.search(old) and CHECKS.search(new) and not re.match(r"\s*(it|test|describe|def|func)\b", new) and old.strip() != new.strip() and VALUE.sub("#", old).strip() == VALUE.sub("#", new).strip():
                        said["WEAKER"].append((c.name, i, f"the expected result was changed together with the code: {' '.join(old.split())[:80]}  →  {' '.join(new.split())[:80]}"))
        elif c.end in CODE or c.end in (".yml", ".yaml", ".toml", ".json", ".cfg", ".ini", ".cjs", ".mjs"):
            before = "\n".join(x for _, x in c.gone)
            for i, line in c.added:
                for pattern, what in QUIET:
                    m = pattern.search(line)
                    if m and len(pattern.findall(before)) < len(pattern.findall("\n".join(x for _, x in c.added))):
                        said["WEAKER"].append((c.name, i, f"{what}: {' '.join(line.split())[:90]}"))
                        break
            for old, new, i in c.pairs:
                x, y = LOOSER.search(old), LOOSER.search(new)
                if x and y and x[1] == y[1] and x[2].lower() != y[2].lower() and (y[2].lower() in ("false", "off", "0") or x[2].isdigit() and y[2].isdigit() and (int(y[2]) < int(x[2])) != (x[1].lower() == "max-warnings")):
                    said["WEAKER"].append((c.name, i, f"{x[1]}: {x[2]} → {y[2]}"))
        if c.end in CODE and not c.test and c.new:
            new_lines = {i for i, _ in c.added}
            for m in re.finditer(r"^[ \t]*except\b[^\n]*:\s*(?:#[^\n]*)?\n?\s*(?:pass|\.\.\.|continue)\s*$|\bcatch\s*(?:\([^)]*\))?\s*\{\s*(?://[^\n]*\n\s*)?\}|\.catch\(\s*\(?\w*\)?\s*=>\s*(?:\{\s*\}|null|undefined)\s*\)|^\s*rescue\b[^\n]*\n\s*(?:nil\s*)?end", c.new, re.M):
                i = c.new.count("\n", 0, m.start() + len(m[0]) - len(m[0].lstrip())) + 1
                if i in new_lines:
                    said["WEAKER"].append((c.name, i, "an error is caught and thrown away; nobody will hear of it"))
            stops = re.compile(r"\b(raise|throw|panic!?|abort|reject)\b|\breturn\s+(?:res(?:ponse)?\.status\(4|.*\b(?:Unauthorized|Forbidden|BadRequest)|.*\b4(?:00|01|03|22)\b)")
            real = lambda x: stops.search(x) and not re.match(r"\s*(#|//|\*)", x)
            minus, plus = sum(bool(real(x)) for _, x in c.gone), sum(bool(real(x)) for _, x in c.added)
            if minus - plus >= 1 and c.kind != "D" and len(c.gone) < 400:
                first = next((x.strip() for _, x in c.gone if real(x) and x.strip() not in {y.strip() for _, y in c.added}), "")
                if first:
                    said["WEAKER"].append((c.name, 0, f"{minus - plus} place{'s' * (minus - plus != 1)} fewer where wrong input is refused, such as: {first[:90]}"))
    # ---- left over
    tool = re.compile(r"(^|/)(scripts?|bin|cli|cmd|tools?|examples?|demo|benchmarks?)/|\.sh$|\.md$")
    for c in code_changes:
        if c.test:
            continue
        old = c.old or ""
        for i, line in c.added:
            for pattern, what in LEFT:
                m = pattern.search(line)
                if m and not re.match(r"\s*(//|#|\*)", line) and not (what == "console.log" and (tool.search(c.name) or old.count("console.log") > 3)):
                    said["LEFT OVER"].append((c.name, i, f"{what}: {' '.join(line.split())[:90]}"))
                    break
            m = re.search(r"\b(TODO|FIXME|XXX|HACK)\b[^\n]*", line)
            if m and m[0] not in old:
                said["LEFT OVER"].append((c.name, i, " ".join(m[0].split())[:100]))
        run = []
        for i, line in [*c.added, (0, "")]:
            if re.match(r"\s*(//|#)\s*(?:[\w.\[\]'\"]+\s*(?:=|\().*[;,)\]}:]\s*$|(?:if|for|while|return|const|let|var|def|import|from|await|raise|throw|yield)\b.*[;:({})]\s*$|[})\]]+;?\s*$)", line) and (not run or i == run[-1] + 1):
                run.append(i)
            else:
                if len(run) >= 3:
                    said["LEFT OVER"].append((c.name, run[0], f"{len(run)} lines of code as a comment; git remembers the old version"))
                run = [i] if re.match(r"\s*(//|#)\s*(?:if|for|return|const|let|def|import)\b.*[;:({})]\s*$", line) else []
    # ---- forgotten
    for c in changes:
        base_name = Path(c.name).name
        if base_name in LOCKS and c.kind == "M" and c.old and c.new:
            here = Path(c.name).parent
            locks = [d / x for d in [here, *here.parents] for x in LOCKS[base_name] if (top / d / x).exists()]
            new_names = depends(c.new, base_name) - depends(c.old, base_name)
            if depends(c.new, base_name, True) != depends(c.old, base_name, True) and locks and not any(x.as_posix() in names for x in locks):
                said["FORGOTTEN"].append((c.name, 0, f"packages changed, but {locks[0].as_posix()} did not; install again and add it"))
            if new_names:
                said["FORGOTTEN"].append((c.name, 0, f"new package{'s' * (len(new_names) != 1)}: {', '.join(sorted(new_names)[:8])}. Is the name right, is it kept up to date, does the license fit?"))
        if re.search(r"(^|/)(migrations?|migrate|alembic/versions|db/migrate)/", c.name) and c.kind == "M" and (c.end == ".sql" or re.match(r"(V?\d{2,}|[0-9a-f]{12}_)", base_name) and c.end in (".py", ".rb", ".ts", ".js", ".php")):
            said["FORGOTTEN"].append((c.name, 0, "a migration that exists already was changed; databases that ran it will not run it again. Write a new one"))
    example = next((n for n in (".env.example", ".env.sample", ".env.template") if (top / n).exists()), None)
    if example:
        known = (now(example) or b"").decode("utf-8", "replace")
        for c in code_changes:
            for i, line in c.added:
                for m in re.finditer(r"process\.env\.([A-Z][A-Z0-9_]+)|os\.(?:environ\.get|getenv)\(\s*[\"']([A-Z][A-Z0-9_]+)|os\.environ\[[\"']([A-Z][A-Z0-9_]+)|import\.meta\.env\.([A-Z][A-Z0-9_]+)|\benv\(\s*[\"']([A-Z][A-Z0-9_]+)", line):
                    name = next(filter(None, m.groups()))
                    if name not in known and name not in ("NODE_ENV", "CI", "PATH", "HOME", "DEV", "PROD", "MODE") and name not in (c.old or ""):
                        said["FORGOTTEN"].append((c.name, i, f"the new setting {name} is missing in {example}"))
    logic = [c for c in code_changes if not c.test and c.end not in (".sh", ".sql") and not re.search(r"\.config\.|(^|/)(examples?|docs?|scripts?)/", c.name) and len(c.added) + len(c.gone) > 3]
    if logic and not any(c.test for c in changes) and any(TEST.search(f) for f in files):
        said["FORGOTTEN"].append(("", 0, f"{len(logic)} file{'s' * (len(logic) != 1)} with code changed and not one test: {', '.join(c.name for c in sorted(logic, key=lambda c: -len(c.added))[:5])}"))
    # ---- report
    plus, minus = sum(len(c.added) for c in changes), sum(len(c.gone) for c in changes)
    print(f"{title}: {len(names)} file{'s' * (len(names) != 1)}, {plus} lines new, {minus} gone")
    meaning = {"BROKEN": "will fail or must not leave this computer", "WEAKER": "checks that were lowered; each one needs a reason", "FORGOTTEN": "belongs to this change", "LEFT OVER": "probably meant to be removed"}
    total = 0
    for group in ("BROKEN", "WEAKER", "FORGOTTEN", "LEFT OVER"):
        items = list(dict.fromkeys(said[group]))
        if items:
            print(f"\n{group}: {meaning[group]}")
        total += len(items)
        for n, i, text in items[:25]:
            print(f"  {n}{f':{i}' if i else ''}{'  ' if n else ''}{text}")
        if len(items) > 25:
            print(f"  … {len(items) - 25} more")
    risk = lambda c: len(c.added) + len(c.gone) / 2 + 60 * bool(re.search(r"auth|login|permission|payment|price|invoice|token|password|crypt|migrat|delete|security|\bsql\b|session|role", c.name + " ".join(x for _, x in c.added)[:20000], re.I)) - 40 * c.test
    order = sorted((c for c in code_changes if c.added), key=risk, reverse=True)
    if len(order) > 2:
        print("\nread these first: " + ", ".join(f"{c.name} (+{len(c.added)})" for c in order[:5]))
    print(f"\n{total} thing{'s' * (total != 1)} to look at" if total else "\nnothing noticed; that does not mean it is right")
    sys.exit(1 if said["BROKEN"] or said["WEAKER"] else 0)


def valid(c):
    """Whether the file could be read before the change."""
    try:
        json.loads(c.old) if c.end == ".json" else ast.parse(c.old)
        return True
    except (ValueError, SyntaxError):
        return False


def depends(text, kind, versions=False):
    """The packages that a file asks for."""
    if kind in ("package.json", "composer.json"):
        try:
            data = json.loads(text)
        except ValueError:
            return set()
        out = {(k, str(v)) for g in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies", "require", "require-dev") for k, v in (data.get(g) or {}).items()} if isinstance(data, dict) else set()
    else:
        out = {(m[1], m[2]) for m in re.finditer(r"^\s*[\"']?([A-Za-z][\w./-]+)[\"']?\s*(?:=|:|\s|[<>=~^!]=)\s*[\"']?([\^~<>=]*v?\d[^\s\"',]*)", text, re.M) if m[1] not in ("version", "python", "edition", "requires-python", "sdk", "go", "line-length", "target-version")}
    return out if versions else {k for k, _ in out}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
