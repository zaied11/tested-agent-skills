#!/usr/bin/env python3
"""Find what keeps an agent skill from loading, starting at the right moment, or working on another computer.

  python skill_doctor.py FOLDER_OR_ZIP          one skill, or a folder with many
  python skill_doctor.py FOLDER_OR_ZIP --run    also start every Python and shell script with --help (only for skills you trust)
"""
import argparse
import ast
import difflib
import io
import json
import math
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

OPEN = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}  # agentskills.io/specification
CLAUDE_CODE = OPEN | {"when_to_use", "argument-hint", "arguments", "disable-model-invocation", "user-invocable", "disallowed-tools", "model", "effort", "context", "agent", "background", "hooks", "paths", "shell"}
ELSEWHERE = {"version", "author", "tags", "homepage", "repository", "category", "tools", "keywords", "title", "summary", "emoji", "triggers", "globs", "language", "requires", "dependencies"}
STANDARD = set(getattr(sys, "stdlib_module_names", ())) or set("abc argparse array ast asyncio base64 binascii bisect builtins bz2 calendar cmath codecs collections colorsys concurrent configparser contextlib contextvars copy csv ctypes curses dataclasses datetime dbm decimal "
    "difflib dis doctest email encodings ensurepip enum errno faulthandler fcntl filecmp fileinput fnmatch fractions ftplib functools gc getopt getpass gettext glob graphlib grp gzip hashlib heapq hmac html http imaplib imghdr importlib inspect io ipaddress itertools json keyword "
    "linecache locale logging lzma mailbox marshal math mimetypes mmap msvcrt multiprocessing netrc numbers operator optparse os pathlib pdb pickle pickletools pkgutil platform plistlib poplib posixpath pprint profile pstats pty pwd py_compile pyclbr pydoc queue quopri random re "
    "readline reprlib resource runpy sched secrets select selectors shelve shlex shutil signal site smtplib sndhdr socket socketserver sqlite3 ssl stat statistics string stringprep struct subprocess symtable sys sysconfig syslog tabnanny tarfile telnetlib tempfile termios textwrap "
    "threading time timeit tkinter token tokenize tomllib trace traceback tracemalloc tty turtle types typing unicodedata unittest urllib uuid venv warnings wave weakref webbrowser winreg winsound wsgiref xml xmlrpc zipapp zipfile zipimport zlib zoneinfo __future__ _thread".split())
PACKAGE = {"yaml": "pyyaml", "cv2": "opencv", "PIL": "pillow", "bs4": "beautifulsoup", "docx": "python-docx", "pptx": "python-pptx", "fitz": "pymupdf", "sklearn": "scikit-learn", "dotenv": "python-dotenv", "dateutil": "dateutil", "google": "google", "Crypto": "pycryptodome", "skimage": "scikit-image",
           "serial": "pyserial", "usb": "pyusb", "jwt": "pyjwt", "attr": "attrs", "pkg_resources": "setuptools", "win32com": "pywin32"}
WHEN = re.compile(r"\b(use (this|it|when|for|to|if|after|before|whenever|proactively|only|as|on|in|at|with)|when(ever)? |trigger|if the user|for (any|tasks|questions)|before |after |activate|invoke|run this|call this|asks?|mention|must be used)|使用|用于|当|時に|場合|して|사용|때|usar|cuando|quando|lorsque|"
                  r"utiliser|wenn|verwend|nutz|использ|когда|при |استخدم|عند|لـ|kullan|ne zaman|gunakan|ketika|dùng|khi|जब|उपयोग", re.I)
STOPWORDS = set("the a an and or of to for in on with when use this that it is are be by from as at not user users asks ask any all your you skill skills want wants needs need using used new such into their its if about more do does can will has have what how one also other like via per each mentions says "
                "work working help helps create creating review before after between them these those than then so but only even specific including based them they which who whether".split())


class Skill:
    def __init__(self, top, files, title, around=()):
        self.top, self.files, self.title, self.around = top, files, title, set(around)
        self.name = next((n for n in files if posixpath.basename(n).lower() == "skill.md" and posixpath.dirname(n) == top), None)
        self.said, self.front, self.body, self.own = [], {}, "", False

    def say(self, level, where, message):
        if (level, where, message) not in self.said:
            self.said.append((level, where, message))

    def inside(self, name):
        return name[len(self.top):].lstrip("/") if self.top else name

    def text(self, name):
        return self.files[name].decode("utf-8", "replace")


def yaml(block, say):
    """The simple YAML of a frontmatter as {key: text}, naming what a real YAML reader would refuse or read differently."""
    out, key, lines, i = {}, None, block.split("\n"), 0
    while i < len(lines):
        line, n = lines[i], i + 2
        i += 1
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if "\t" in line[:len(line) - len(line.lstrip())]:
            say("ERROR", n, "a tab at the start of the line; YAML allows only spaces there, and the skill will not load")
            continue
        if line[0] == " " or line.startswith("- "):
            m = re.match(r"\s*([\w.-]+):(?:\s+(.*))?$", line)
            if key is not None and out.get(key) is None and not m and not re.match(r"\s*-\s", line):
                out[key], quoted = line.strip(), False  # the text begins on the line after its name
            elif key is not None and not isinstance(out.get(key), str):
                out[key] = {**(out[key] or {}), **({m[1]: (m[2] or "").strip("\"' ")} if m else {line.strip(): ""})}
            elif key is not None:
                out[key] = (out[key] + " " + line.strip()).strip()
                if re.search(r"[^\s\"'].*:\s", line) and not quoted:
                    say("ERROR", n, "a colon followed by a space inside a text without quotes; YAML reads it as a new field and the skill will not load. Put the whole text in quotes")
            continue
        m = re.match(r"([\w.-]+)\s*:(?:\s+(.*)|$)", line)
        if not m:
            say("ERROR", n, f"\"{line.strip()[:60]}\" is no field; the skill will not load" + (" (a space is missing after the colon)" if re.match(r"[\w-]+:\S", line) else ""))
            continue
        key, value = m[1], (m[2] or "").strip()
        if key in out:
            say("ERROR", n, f"{key} stands there twice")
        quoted = value[:1] in "\"'" and bool(value)
        if value[:1] in "|>" and re.fullmatch(r"[|>][+-]?\d?", value):
            part = []
            while i < len(lines) and (not lines[i].strip() or lines[i][0] == " "):
                part.append(lines[i].strip())
                i += 1
            out[key] = (" " if value[0] == ">" else "\n").join(part).strip()
            continue
        if quoted:
            whole = value
            while i < len(lines) and not re.search(r"(?<!\\)" + re.escape(value[0]) + r"\s*(#.*)?$", whole[1:]) and lines[i][:1] == " ":
                whole, i = whole + " " + lines[i].strip(), i + 1
            q = value[0]
            m = re.fullmatch(r'"((?:[^"\\]|\\.)*)"\s*(#.*)?' if q == '"' else r"'((?:[^']|'')*)'\s*(#.*)?", whole)
            if not m:
                say("ERROR", n, f"the quotes around {key} do not close properly; the skill will not load" + (" (write '' for an apostrophe inside single quotes)" if q == "'" else " (write \\\" inside double quotes)"))
                out[key] = whole.strip(q)
            else:
                out[key] = re.sub(r"\\(.)", r"\1", m[1]) if q == '"' else m[1].replace("''", "'")
            continue
        if not value:
            out[key] = None
            continue
        if value[:1] in "@`%&*!{}[],|>" and not (value[0] in "[{" and value[-1] in "]}"):
            say("ERROR", n, f"{key} starts with {value[0]}, which has a meaning in YAML; put the text in quotes")
        elif re.search(r":(\s|$)", value) and value[0] not in "[{":
            say("ERROR", n, f"{key} has a colon followed by a space but no quotes; YAML refuses it and the skill will not load. Put the whole text in quotes")
        elif re.search(r"\s#", value):
            say("ERROR", n, f"everything after # in {key} is read as a remark and lost; put the text in quotes")
            value = re.split(r"\s#", value)[0]
        out[key] = value
    return out


def frontmatter(s):
    raw = s.files[s.name]
    say = lambda level, n, message: s.say(level, f"SKILL.md:{n}" if n else "SKILL.md", message)
    if posixpath.basename(s.name) != "SKILL.md":
        say("ERROR", 0, f"the file is called {posixpath.basename(s.name)}; most agents look for SKILL.md in exactly this spelling")
    if raw.startswith(b"\xef\xbb\xbf"):
        say("ERROR", 1, "an invisible sign (BOM) stands before the ---, so some agents do not see the fields; save the file as UTF-8 without BOM")
    try:
        text = raw.decode("utf-8-sig").replace("\r\n", "\n")
    except UnicodeDecodeError:
        say("ERROR", 0, "the file is not UTF-8")
        text = raw.decode("utf-8", "replace")
    m = re.match(r"---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)", text, re.S)
    if not m:
        say("ERROR", 1, "the fields must start with --- on the very first line and end with ---" + ("; there is something before the first ---" if re.match(r"\s+---", text) else ""))
        s.body = text
        return
    s.front, s.body, s.start = yaml(m[1], say), text[m.end():], text.count("\n", 0, m.end())
    line = lambda key: next((i for i, x in enumerate(m[1].split("\n"), 2) if x.startswith(f"{key}:")), 0)
    name, folder = s.front.get("name"), posixpath.basename(s.top) or s.title
    if not isinstance(name, str) or not name:
        say("ERROR", 0, "the field name is missing" + ("; some agents then take the name of the folder, others refuse the skill" if folder else ""))
    else:
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
            say("ERROR", line("name"), f"name \"{name[:70]}\": only a-z, 0-9 and single hyphens are allowed, 64 at most")
        elif folder and folder != name and (s.top or s.own):
            say("WARN", line("name"), f"name is {name}, the folder is {folder}; they must be the same")
        if re.search("claude|anthropic", name):
            say("WARN", line("name"), "a name with claude or anthropic is refused when the skill is uploaded to Claude")
    about = s.front.get("description")
    at = line("description")
    if not isinstance(about, str) or not about.strip():
        say("ERROR", at, "the field description is missing or empty; the agent has nothing to decide by")
    else:
        if len(about) > 1024:
            say("ERROR", at, f"description has {len(about)} characters; 1,024 is the limit")
        if re.search(r"<[^>]*>|[<>]", about):
            say("ERROR", at, "description contains < or >, which the upload to Claude refuses")
        manual = str(s.front.get("disable-model-invocation", "")).lower() == "true"
        if not manual and not WHEN.search(about) and "when_to_use" not in s.front:
            say("WARN", at, "description says what the skill is, but not when to use it; without that agents often do not start it")
        elif not manual and len(about) < 40:
            say("WARN", at, f"description is very short ({len(about)} characters); add the words people use when they need this")
        if re.match(r"\W*(I|you|we)('m| am| can| will| help| should| are)?\b", about) or re.search(r"\bI can (help|do)\b", about):
            say("WARN", at, "description speaks as I or you; it is read together with those of other skills, so write \"Checks …\", \"Makes …\"")
    for key in s.front:
        if key in OPEN:
            continue
        if key in CLAUDE_CODE:
            say("NOTE", line(key), f"{key} is known to Claude Code only; other agents ignore it, and the validator in Anthropic's skill-creator refuses it")
        else:
            near = difflib.get_close_matches(key, CLAUDE_CODE, 1, 0.75)
            say("WARN" if near or key not in ELSEWHERE else "NOTE", line(key), f"{key} is no field that agents know" + (f"; did you mean {near[0]}?" if near else "; put it under metadata"))
    if "compatibility" in s.front and len(str(s.front["compatibility"] or "")) > 500:
        say("ERROR", line("compatibility"), "compatibility is longer than 500 characters")


def tokens(text):
    dense = len(re.findall("[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]", text))
    return round(dense * 1.1 + (len(text) - dense) / 4)


REFERENCE = re.compile(r"(?<![\w/.~$:@-])((?:\./|\$\{CLAUDE_SKILL_DIR\}/|\{baseDir\}/|<skill-dir>/)?(?:scripts|references?|assets|templates|examples|resources|data|docs|agents|rules|prompts|lib|workflows|tools|hooks|commands)[/\\][\w./\\@-]*\w\.\w{1,8})(?![\w/*{<])")


def references(s):
    """Files that the instructions name but that are not there, and files that nothing names."""
    texts = {n: s.text(n) for n in s.files if posixpath.splitext(n)[1].lower() in (".md", ".mdx", ".txt", ".html") or n == s.name}
    lower = {n.lower(): n for n in s.files}
    folders = {posixpath.dirname(n) for n in s.files}
    tops = {f[len(s.top):].lstrip("/").split("/")[0] for f in folders}
    used, reached, named = set(), {s.name}, set()
    queue = [s.name]
    while queue:
        n = queue.pop()
        text = s.body if n == s.name else "" if re.search(r"(^|/)templates?/", s.inside(n)) else texts.get(n, "")
        first = getattr(s, "start", 0) if n == s.name else 0
        fence = None
        for i, line in enumerate(text.split("\n"), first + 1):
            m = re.match(r"\s*(```+|~~~+)", line)
            if m:
                fence = None if fence else m[1]
            found = [(m[1], "code") for m in REFERENCE.finditer(line)]
            if fence and not re.search(r"(^|[\s$])(python3?|node|bash|sh|npx|bun|uv|deno|ruby|\./)", line):
                continue  # an example of a file or a drawing of folders
            if not fence:
                found += [(m[1], "link") for m in re.finditer(r"\]\(\s*<?([^)\s>#?]+)", re.sub(r"`[^`]*`", "", line)) if not re.match(r"[a-z][\w+.-]*:|/|#|\{|mailto", m[1], re.I)]
            for word, kind in found:
                plain = re.sub(r"^(\./|\$\{CLAUDE_SKILL_DIR\}/|\{baseDir\}/|<skill-dir>/)", "", word)
                if "\\" in plain and re.search(r"❌|\bnot\b|\bavoid|\bwrong\b|\bbad\b", line, re.I):
                    continue
                if "\\" in plain and kind == "code" and re.search(r"\\\w", plain):
                    s.say("WARN", f"{s.inside(n)}:{i}", f"{plain} is written with \\; use /, which works on every system")
                    plain = plain.replace("\\", "/")
                tries = [posixpath.normpath(posixpath.join(d, plain)) for d in (posixpath.dirname(n), s.top)]
                hit = next((t for t in tries if t in s.files), None)
                if hit:
                    used.add(hit)
                    if hit not in reached:
                        reached.add(hit)
                        queue.append(hit)
                    continue
                above = posixpath.dirname(s.top)
                while above and not hit:  # a skill inside another one uses the files of the outer one
                    hit, above = posixpath.normpath(posixpath.join(above, plain)) in s.around, posixpath.dirname(above)
                if hit:
                    continue
                other = next((lower[t.lower()] for t in tries if t.lower() in lower), None)
                if other:
                    s.say("ERROR", f"{s.inside(n)}:{i}", f"{plain} is written differently from the file, {s.inside(other)}; it works on Windows and Mac but not on Linux")
                    used.add(other)
                elif any(t.rstrip("/") in folders for t in tries) or not re.search(r"\.\w+$", plain):
                    continue
                elif re.search(r"\bskills?('s)?\b.*\bskill|`[\w-]+`('s)? skill|\bskill's\b|\bsee its\b|\*\*[\w-]+\*\* \(|\bin (the )?`?[\w-]+`?'s\b", line, re.I) and n != s.name:
                    continue  # a file of another skill
                elif kind == "link" or not re.search(r"\b(e\.g\.|for example|such as|create|creates|write|writes|written|generate[sd]?|output|save[sd]?|your project|the project|the repo\w*|their|examples?|new|add|would|if (it|they|present|there)|optional|like)\b", line, re.I) and (plain.split("/")[0] in tops or n == s.name and re.match(r"(scripts|references?|assets|templates)/", plain)):
                    if re.search(r"[<>{}*$]|\b(foo|bar|your|my|name|example|xxx?)\b", plain, re.I) or tries[0].startswith("..") or tries[-1].startswith("..") or s.top and not tries[0].startswith(s.top):
                        continue
                    if plain in named:
                        continue
                    named.add(plain)
                    s.say("ERROR" if kind == "link" or fence else "WARN", f"{s.inside(n)}:{i}", f"{plain} is named here, but there is no such file in the skill")
    everything = "\n".join([s.body, *texts.values()])
    code = "\n".join(s.text(n) for n in s.files if posixpath.splitext(n)[1].lower() in (".py", ".js", ".mjs", ".cjs", ".ts", ".sh", ".rb", ".json", ".yaml", ".yml"))
    lost = []
    for n in s.files:
        base, stem = posixpath.basename(n), posixpath.splitext(posixpath.basename(n))[0]
        inside = s.inside(n)
        if n == s.name or n in used or n in reached or base.startswith((".", "__init__", "LICENSE", "LICENCE", "NOTICE", "README", "CHANGELOG", "CREDITS", "CONTRIBUTING", "SECURITY", "AGENTS", "CLAUDE", "package", "requirements", "pyproject", "tsconfig", "uv.lock", "Cargo", "go.")) or re.search(r"(^|/)(tests?|evals?|__tests__|agents|\.\w+|node_modules)/|(^|[_.-])test\b", inside):
            continue
        folder = posixpath.dirname(inside)
        if base in everything or re.search(rf"(?<!\w){re.escape(stem)}(?!\w)", code + everything) and len(stem) > 2 or folder and any(re.search(rf"(?<!\w){re.escape(x)}(?!\w)", everything + code) for x in (folder, posixpath.basename(folder)) if x not in ("scripts", "references", "assets")):
            continue
        lost.append(inside)
    if lost:
        s.say("WARN", "", f"nothing in the skill names {', '.join(sorted(lost)[:6])}" + (f" and {len(lost) - 6} more" if len(lost) > 6 else "") + "; the agent will not know that it is there")
    return everything


def scripts(s, everything, run):
    local = {posixpath.splitext(posixpath.basename(n))[0] for n in s.files if n.endswith(".py")} | {part for n in s.files for part in s.inside(n).split("/")[:-1]}
    needs = defaultdict(list)
    declared = everything.lower() + " ".join(s.text(n).lower() for n in s.files if posixpath.basename(n).lower() in ("requirements.txt", "pyproject.toml", "package.json", "environment.yml"))
    for n, raw in s.files.items():
        end, inside = posixpath.splitext(n)[1].lower(), s.inside(n)
        if end in (".sh", ".bash", ".zsh") or raw.startswith((b"#!/bin/bash", b"#!/usr/bin/env bash", b"#!/bin/sh")):
            if b"\r\n" in raw:
                s.say("ERROR", inside, "the lines end the Windows way, and the script stops with an error on Mac and Linux")
            tool, args = shutil.which("bash"), ["-n"]
            kind = ".sh"
        elif end in (".js", ".mjs", ".cjs"):
            tool, args, kind = shutil.which("node"), ["--check"], end
        elif end == ".json":
            try:
                json.loads(raw.decode("utf-8-sig"))
            except ValueError as e:
                if not re.search(rb"^\s*//", raw, re.M) and b"{{" not in raw:
                    s.say("ERROR", inside, f"is not valid JSON: {e}")
            continue
        elif end == ".py":
            text = raw.decode("utf-8", "replace")
            try:
                tree = ast.parse(text)
            except (SyntaxError, ValueError) as e:
                if "{{" not in text:
                    s.say("ERROR", f"{inside}:{getattr(e, 'lineno', 0) or 0}", f"Python cannot read this: {getattr(e, 'msg', e)}")
                continue
            guarded = {id(x) for t in ast.walk(tree) if isinstance(t, ast.Try) for b in t.body for x in ast.walk(b)}
            for x in ast.walk(tree):
                names = [a.name for a in x.names] if isinstance(x, ast.Import) else [x.module] if isinstance(x, ast.ImportFrom) and x.module and not x.level else []
                for name in {q.split(".")[0] for q in names}:
                    if name in STANDARD or name in local or id(x) in guarded or "# /// script" in text:
                        continue
                    known = PACKAGE.get(name, name).lower()
                    if known not in declared and name.lower() not in declared and known.replace("-", "_") not in declared:
                        needs[PACKAGE.get(name, name)].append(f"{inside}:{x.lineno}")
                if isinstance(x, ast.Call) and isinstance(x.func, ast.Name) and x.func.id == "input" and not re.search(r"(^|/)tests?/", inside):
                    s.say("WARN", f"{inside}:{x.lineno}", "waits for the keyboard; an agent cannot type there and hangs. Take the answer as an option")
            continue
        else:
            continue
        if tool:
            with tempfile.TemporaryDirectory() as d:
                f = Path(d) / ("a" + kind)
                f.write_bytes(raw.replace(b"\r\n", b"\n"))
                try:
                    r = subprocess.run([tool, *args, str(f)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
                except (OSError, subprocess.TimeoutExpired):
                    continue
            if r.returncode and not re.search(r"Cannot use import statement|Unexpected token 'export'|ERR_MODULE|require is not defined", r.stderr) and b"{{" not in raw:
                why = next((x for x in r.stderr.splitlines() if re.search(r"Error|error|unexpected|syntax", x)), "").replace(str(f), "")
                s.say("ERROR", inside, f"cannot be read as a program: {why.strip(': ')[:120]}")
    for package, places in needs.items():
        more = len({p.split(":")[0] for p in places}) - 1
        s.say("WARN", places[0], f"needs the package {package}" + (f", as {more} more file{'s' * (more != 1)} do" if more else "") + ", and the instructions do not say so")
    for i, line in enumerate(s.body.split("\n"), getattr(s, "start", 0) + 1):  # options that the script does not have
        for m in re.finditer(r"(?:python3?|node|bash|sh|uv run|bun|npx tsx)\s+(?:\S*/)?((?:scripts|tools|lib)/[\w./-]+\.(?:py|js|mjs|ts|sh))((?:\s+[^`|;&]*)?)", line):
            n = next((f for f in s.files if s.inside(f) == m[1]), None)
            if not n:
                continue
            code = s.text(n) + "".join(s.text(f) for f in s.files if f.endswith(posixpath.splitext(n)[1]) and f != n)
            for option in set(re.findall(r"(?<![\w-])--[a-z][\w-]*", re.sub(r"\s#.*", "", m[2]))) - {"--help"}:
                if option not in code and option[2:] not in code and option[2:].replace("-", "_") not in code and not re.search(r"\b(fire|click|typer)\b", code):
                    s.say("ERROR", f"SKILL.md:{i}", f"{option} is used here, but {m[1]} does not know it")
    if run:
        with tempfile.TemporaryDirectory() as d:
            for n, raw in s.files.items():
                f = Path(d) / s.inside(n)
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_bytes(raw)
            for n in s.files:
                inside = s.inside(n)
                if re.match(r"scripts/[\w.-]+\.(py|sh)$", inside) and b"__name__" in s.files[n] + b"__name__" * inside.endswith(".sh"):
                    try:
                        r = subprocess.run([sys.executable if inside.endswith(".py") else "bash", str(Path(d) / inside), "--help"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20, stdin=subprocess.DEVNULL, cwd=d)
                        if r.returncode and "Traceback" in r.stderr:
                            s.say("ERROR", inside, f"stops with an error when it is asked for --help: {r.stderr.strip().splitlines()[-1][:140]}")
                    except subprocess.TimeoutExpired:
                        s.say("WARN", inside, "does not answer to --help within 20 seconds")
                    except OSError:
                        pass


def content(s):
    lines = s.body.count("\n") + 1
    if not s.body.strip():
        s.say("ERROR", "SKILL.md", "there are no instructions after the fields")
    size = tokens(s.body)
    if lines > 500 or size > 5000:
        s.say("WARN", "SKILL.md", f"{lines} lines, about {size:,} tokens, all loaded at once; the specification advises less than 500 lines and 5,000 tokens. Move details into files that are read when needed")
    fence = None
    for i, line in enumerate(s.body.split("\n"), getattr(s, "start", 0) + 1):
        if re.match(r"\s*(```|~~~)", line):
            fence = not fence
        m = re.search(r"(?<![\w.])(/Users/(?!you\b|name\b|username\b|me\b|\w*user\w*\b)[a-z][\w.-]+/|/home/(?!user\b|you\b|claude\b|\w*user\w*\b|node\b|ubuntu\b)[a-z][\w.-]+/|C:\\Users\\(?!you\b|name\b|\w*user\w*\b|me\b)\w+\\)", line)
        if m:
            s.say("WARN", f"SKILL.md:{i}", f"{m[1]} is a folder on the computer of the author")
        if re.search(r"\[(TODO|TBD|INSERT|FILL IN)\b[^\]]*\](?!\()|^\W*(TODO|TBD)\b", line) and not fence and "`" not in line:
            s.say("WARN", f"SKILL.md:{i}", f"unfinished: {line.strip()[:70]}")
    for n, raw in s.files.items():
        inside = s.inside(n)
        if re.search(r"(^|/)(\.DS_Store|Thumbs\.db|__pycache__|node_modules|\.git|__MACOSX|\.venv|\.idea)(/|$)|\.pyc$", inside):
            s.say("WARN", inside.split("/")[0], "does not belong into a skill; leave it out")
        elif re.fullmatch(r"(.*/)?\.env(\.local)?", inside):
            s.say("ERROR", inside, "holds passwords and keys as a rule; do not share it")
        elif len(raw) > 5_000_000:
            s.say("WARN", inside, f"{len(raw) / 1e6:.0f} MB; large files slow every installation")


def rivals(skills):
    """Pairs of skills that an agent can hardly tell apart."""
    words = {}
    for s in skills:
        about = s.front.get("description")
        if isinstance(about, str) and str(s.front.get("disable-model-invocation", "")).lower() != "true":
            words[s] = Counter(w for w in re.findall(r"[^\W\d_]{3,}", about.lower()) if w not in STOPWORDS)
    seen = Counter(w for c in words.values() for w in c)
    weight = lambda c: {w: math.log(1 + len(words) / seen[w]) for w in c}
    vectors, keys = {s: weight(c) for s, c in words.items()}, list(words)
    size = {s: math.sqrt(sum(x * x for x in v.values())) or 1 for s, v in vectors.items()}
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            both = vectors[a].keys() & vectors[b].keys()
            alike = sum(vectors[a][w] * vectors[b][w] for w in both) / size[a] / size[b]
            if alike > 0.55 and a.front.get("name") != b.front.get("name"):
                yield alike, a, b, sorted(both, key=lambda w: -vectors[a][w])[:6]


def load(path):
    """{name: bytes} of a folder or ZIP."""
    if path.is_file():
        try:
            z = zipfile.ZipFile(path)
        except zipfile.BadZipFile:
            sys.exit(f"error: {path} is not a ZIP or .skill file")
        return {i.filename.replace("\\", "/"): z.read(i) for i in z.infolist() if not i.is_dir() and not i.flag_bits & 1}
    skip = {".git", "node_modules"}
    return {f.relative_to(path).as_posix(): f.read_bytes() for f in sorted(path.rglob("*")) if f.is_file() and not skip & set(f.relative_to(path).parts)}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("path", type=Path)
    p.add_argument("--run", action="store_true", help="start the scripts with --help")
    a = p.parse_args()
    if not a.path.exists():
        sys.exit(f"error: {a.path} does not exist")
    files = load(a.path)
    tops = sorted({posixpath.dirname(n) for n in files if posixpath.basename(n).lower() == "skill.md"}, key=lambda t: (-len(t), t))
    if not tops:
        sys.exit("error: there is no SKILL.md in it")
    parts = defaultdict(dict)
    for n, raw in files.items():
        top = next((t for t in tops if not t or n.startswith(t + "/")), None)
        if top is not None:
            parts[top][n] = raw
    skills = []
    for top in sorted(tops):
        s = Skill(top, parts[top], a.path.resolve().name if a.path.is_dir() else a.path.stem, files)
        s.own = a.path.is_dir() and not (a.path / ".git").exists()  # the folder carries the name that the skill will have
        frontmatter(s)
        content(s)
        scripts(s, references(s), a.run)
        skills.append(s)
        if a.path.is_file() and top.count("/") > 0 and len(tops) == 1:
            s.say("ERROR", "", f"SKILL.md lies {top.count('/') + 1} folders deep in the ZIP; Claude looks for it at the top or in one folder")
    names = defaultdict(list)
    for s in skills:
        names[s.front.get("name")].append(s)
    for name, same in names.items():
        if name and len(same) > 1 and len({s.files[s.name] for s in same}) > 1:
            same[0].say("WARN", "", f"{len(same)} different skills are called {name}: {', '.join(x.top or '.' for x in same[:4])}; only one of them is used")
    order, count, quiet = {"ERROR": 0, "WARN": 1, "NOTE": 2}, Counter(), 0
    for s in skills:
        found = sorted(s.said, key=lambda x: order[x[0]])
        count.update(x[0] for x in found)
        if not [x for x in found if x[0] != "NOTE"] and len(skills) > 3:
            quiet += 1
            continue
        print(f"\n{s.front.get('name') or s.title}" + (f" ({s.top})" if s.top and len(skills) > 1 else ""))
        for level, where, message in found or [("fine", "", "nothing wrong found")]:
            print(f"  {level:5} {where + ': ' if where else ''}{message}")
    for alike, x, y, words in sorted(rivals(skills), key=lambda r: -r[0])[:10]:
        count["WARN"] += 1
        print(f"\n  WARN  {x.front.get('name')} and {y.front.get('name')} answer to the same words ({', '.join(words)}); say in each description when the other one is right")
    about = sum(tokens(str(s.front.get("name", "")) + str(s.front.get("description") or "")) for s in skills if str(s.front.get("disable-model-invocation", "")).lower() != "true")
    print(f"\n{len(skills)} skill{'s' * (len(skills) != 1)}: {count['ERROR']} errors, {count['WARN']} warnings" + (f"; {quiet} without either" if quiet else "") + f". Names and descriptions cost about {about:,} tokens in every conversation.")
    sys.exit(1 if count["ERROR"] or count["WARN"] else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
