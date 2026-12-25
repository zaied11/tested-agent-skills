#!/usr/bin/env python3
"""List the left/right layout code in a Flutter app that will be wrong in Arabic.

  python flutter_rtl_check.py PATH            PATH is a project folder or one .dart file
  python flutter_rtl_check.py PATH --json     machine-readable output

It reports four kinds of problems and never changes a file. Exit code: 0 clean, 1 problems found,
2 usage problem. Needs Python 3.9+, no packages, no network.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", ".dart_tool", "build", "Pods", ".symlinks", "node_modules", ".fvm", "ephemeral"}
SKIP_FILES = re.compile(r"\.(g|freezed|gr|mocks|config|pb|pbenum|pbjson)\.dart$|^app_localizations.*\.dart$")
RTL_AWARE = re.compile(r"rtl|TextDirection|Directionality|is_?arabic|\bisAr\b|languageCode|\blocale\b", re.I)
ADVICE = {
    "padding": "Use EdgeInsetsDirectional.only(start:, end:).",
    "padding-ltrb": "Use EdgeInsetsDirectional.fromSTEB(start, top, end, bottom).",
    "alignment": "Use AlignmentDirectional (centerStart, topEnd...).",
    "text-align": "Use TextAlign.start or TextAlign.end.",
}


def code_only(src):
    """The same text with comments and strings blanked out, so nothing matches inside them."""
    out, i, n = list(src), 0, len(src)
    stack = []  # open ${ ... } blocks: (quote to return to, brace depth)

    def blank(a, b):
        for k in range(a, min(b, n)):
            if out[k] != "\n":
                out[k] = " "

    def string(i, quote, raw):
        """Skip string text from i. Returns the next code position."""
        begin = i
        while i < n:
            if src.startswith(quote, i):
                blank(begin, i + len(quote))
                return i + len(quote)
            if not raw and src[i] == "\\":
                i += 2
            elif not raw and src.startswith("${", i):
                blank(begin, i + 2)
                stack.append([quote, 0])
                return i + 2
            elif src[i] == "\n" and len(quote) == 1:
                break  # unterminated literal
            else:
                i += 1
        blank(begin, i)
        return i

    while i < n:
        if src.startswith("//", i):
            end = src.find("\n", i)
            end = n if end < 0 else end
            blank(i, end)
            i = end
        elif src.startswith("/*", i):
            depth, end = 1, i + 2
            while end < n and depth:
                step = {"/*": 1, "*/": -1}.get(src[end:end + 2], 0)
                depth, end = depth + step, end + (2 if step else 1)
            blank(i, end)
            i = end
        elif src[i] in "'\"":
            quote = src[i] * 3 if src.startswith(src[i] * 3, i) else src[i]
            raw = i > 0 and src[i - 1] == "r" and not (i > 1 and re.match(r"[\w$]", src[i - 2]))
            blank(i, i + len(quote))
            i = string(i + len(quote), quote, raw)
        elif stack and src[i] == "{":
            stack[-1][1] += 1
            i += 1
        elif stack and src[i] == "}":
            if stack[-1][1]:
                stack[-1][1] -= 1
                i += 1
            else:
                quote = stack.pop()[0]
                blank(i, i + 1)
                i = string(i + 1, quote, False)
        else:
            i += 1
    return "".join(out)


def arguments(code, src, open_at):
    """Source text of each argument of the call whose bracket opens at open_at, and where it closes."""
    parts, depth, begin = [], 0, open_at + 1
    for i in range(open_at, len(code)):
        if code[i] in "([{":
            depth += 1
        elif code[i] in ")]}":
            depth -= 1
            if depth == 0:
                parts.append(src[begin:i].strip())
                return [p for p in parts if p], i
        elif code[i] == "," and depth == 1:
            parts.append(src[begin:i].strip())
            begin = i + 1
    return [], open_at


def receiver(code, pos):
    """The call that receives the expression at pos, and the argument text in front of it."""
    depth, i, start = 0, pos - 1, None
    while i >= 0:
        if code[i] in ")]}":
            depth += 1
        elif code[i] in "([{":
            if depth == 0:
                name = re.search(r"([\w.]+)\s*$", code[:i]) if code[i] == "(" else None
                return (name.group(1) if name else ""), code[i + 1 if start is None else start:pos]
            depth -= 1
        elif depth == 0 and code[i] == "," and start is None:
            start = i + 1
        elif depth == 0 and code[i] == ";":
            break
        i -= 1
    return "", code[max(i + 1, 0):pos]


def check(src):
    code, found = code_only(src), []

    def add(kind, pos):
        owner, before = receiver(code, pos)
        if "?" in before and RTL_AWARE.search(before):
            return  # already handled by hand: isRtl ? a : b
        if kind == "alignment" and owner.endswith("Gradient"):
            return
        line = src.count("\n", 0, pos) + 1
        found.append({"kind": kind, "line": line, "code": src.split("\n")[line - 1].strip()[:120]})

    squash = lambda v: re.sub(r"\s+|\bconst\b", "", v)
    for m in re.finditer(r"(?<![\w.$])EdgeInsets\.(only|fromLTRB)\s*\(", code):
        args, _ = arguments(code, src, m.end() - 1)
        if m.group(1) == "fromLTRB":
            if len(args) == 4 and squash(args[0]) != squash(args[2]):
                add("padding-ltrb", m.start())
            continue
        named = dict(re.split(r"\s*:\s*", a, maxsplit=1) for a in args if re.match(r"\w+\s*:", a))
        if ("left" in named or "right" in named) and squash(named.get("left", "0")) != squash(named.get("right", "0")):
            add("padding", m.start())
    for m in re.finditer(r"(?<![\w.$])Alignment\.(?:center|top|bottom)(?:Left|Right)\b", code):
        add("alignment", m.start())
    for m in re.finditer(r"(?<![\w.$])TextAlign\.(?:left|right)\b", code):
        add("text-align", m.start())
    return sorted(found, key=lambda f: f["line"])


def dart_files(root):
    if root.is_file():
        yield root, root.name
        return
    for folder, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS | {"test", "integration_test"})
        for name in sorted(names):
            if name.endswith(".dart") and not SKIP_FILES.search(name):
                path = Path(folder) / name
                yield path, path.relative_to(root).as_posix()


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("path")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    root = Path(a.path)
    if not root.exists():
        print(f"not found: {root}", file=sys.stderr)
        return 2
    count, results = 0, []
    for path, name in dart_files(root):
        try:
            src = path.read_bytes().decode("utf-8")
        except (OSError, UnicodeDecodeError) as e:
            print(f"skipped {name}: {e}", file=sys.stderr)
            continue
        count += 1
        results += [{"path": name, **f, "advice": ADVICE[f["kind"]]} for f in check(src)]
    if a.json:
        print(json.dumps({"files": count, "problems": results}, ensure_ascii=False, indent=2))
    else:
        for r in results:
            print(f"{r['path']}:{r['line']}  {r['advice']}\n    {r['code']}")
        print(f"\n{len(results)} problems in {count} files." if results else f"No problems found in {count} files.")
    return 1 if results else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
