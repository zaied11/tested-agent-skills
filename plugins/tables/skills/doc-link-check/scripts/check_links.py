#!/usr/bin/env python3
"""Find broken links, anchors and images in Markdown files.

  python check_links.py .            a folder, or one file
"""
import argparse
import difflib
import os
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

sys.stdout.reconfigure(encoding="utf-8")
SKIP = {".git", "node_modules", ".venv", "venv", "build", "dist", ".dart_tool", "vendor"}
LINK = re.compile(r"(?<!\\)!?\[(?:[^\[\]]|\[[^\[\]]*\])*\]\(\s*(<[^>]*>|(?:[^()\s]|\([^()\s]*\))*)(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)")
HTML = re.compile(r"<(?:a|img)\b[^>]*?\b(?:href|src)=[\"']([^\"']+)[\"']", re.I)
REF = re.compile(r"(?<![\\\]])\[((?:[^\[\]]|\[[^\[\]]*\])+)\]\[([^\[\]]*)\]")
DEFINE = re.compile(r"^ {0,3}\[([^\]]+)\]:\s*(<[^>]*>|\S+)")


def without_code(text):
    """Blank out code but keep the line numbers."""
    blank = lambda m: re.sub(r"[^\n]", " ", m[0])
    text = re.sub(r"(?ms)^ {0,3}(`{3,}|~{3,})[^\n]*\n.*?(?:^ {0,3}\1[`~]*[ \t]*$|\Z)", blank, text)
    text = re.sub(r"<!--.*?-->", blank, text, flags=re.S)
    return re.sub(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)", blank, text, flags=re.S)


def slug(title):
    title = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", re.sub(r"<[^>]+>", "", title))
    title = re.sub(r"(\*\*|__|\*|~~|`)", "", title).strip().lower()
    return "".join(c for c in title if c in "-_ " or unicodedata.category(c)[0] in "LN" or unicodedata.category(c) in ("Mn", "Mc", "Pc")).replace(" ", "-")


def anchors(text):
    out, seen = set(), {}
    plain = re.sub(r"(?ms)^ {0,3}(`{3,}|~{3,})[^\n]*\n.*?(?:^ {0,3}\1[`~]*[ \t]*$|\Z)", "", text)
    for m in re.finditer(r"(?m)^ {0,3}#{1,6}[ \t]+(.+?)[ \t]*#*[ \t]*$|^(?! {0,3}[-*>#|])(\S[^\n]*)\n {0,3}(?:=+|-{2,})[ \t]*$", plain):
        s = slug(m[1] or m[2])
        n = seen.get(s, 0)
        seen[s] = n + 1
        out.add(f"{s}-{n}" if n else s)
    return out | {m[1] for m in re.finditer(r"<[^>]+\b(?:id|name)=[\"']([^\"']+)[\"']", text)}


def real_case(path):
    """The first part of the path whose upper or lower case differs from the disk, or None."""
    cur = Path(path.anchor)
    for part in path.parts[1:]:
        if part not in os.listdir(cur):
            return next((n for n in os.listdir(cur) if n.lower() == part.lower()), None)
        cur /= part


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("path", type=Path)
    a = p.parse_args()
    if not a.path.exists():
        sys.exit(f"error: {a.path} does not exist")
    root = a.path if a.path.is_dir() else a.path.parent
    files = sorted(f for f in a.path.rglob("*") if f.suffix.lower() in (".md", ".markdown") and not SKIP & set(f.relative_to(root).parts)) if a.path.is_dir() else [a.path]
    top, cache, bad, inside, web = root.resolve(), {}, 0, 0, 0
    while not (top / ".git").exists() and top != top.parent:
        top = top.parent
    top = top if (top / ".git").exists() else root.resolve()
    read = lambda f: f.read_text(encoding="utf-8-sig", errors="replace")
    for f in files:
        text = without_code(read(f))
        links, defined = [], {}
        for n, line in enumerate(text.split("\n"), 1):
            if m := DEFINE.match(line):
                defined[" ".join(m[1].lower().split())] = n
                links.append((n, m[2]))
        links += [(text.count("\n", 0, m.start()) + 1, m[1]) for rx in (LINK, HTML) for m in rx.finditer(text)]
        problems = [(text.count("\n", 0, m.start()) + 1, f"no definition for [{m[2] or m[1]}]") for m in REF.finditer(text)
                    if " ".join((m[2] or m[1]).lower().split()) not in defined]
        for n, target in links:
            target = target.strip("<>").strip()
            if re.match(r"[a-z][a-z0-9+.-]*:|//", target, re.I):
                web += 1
                continue
            inside += 1
            name, _, anchor = target.partition("#")
            name = unquote(name.split("?")[0])
            goal = f.resolve() if not name else (top / name.lstrip("/") if name.startswith("/") else f.resolve().parent / name)
            goal = Path(os.path.normpath(goal))
            if not target:
                problems.append((n, "the link is empty"))
            elif not goal.exists() or real_case(goal):
                other = real_case(goal)
                problems.append((n, f"{target}: " + (f"the name on disk is written {other}" if other else "no such file")))
            elif anchor and goal.suffix.lower() in (".md", ".markdown"):
                have = cache.setdefault(goal, None) or cache.update({goal: anchors(read(goal))}) or cache[goal]
                want = unquote(anchor)
                if want not in have and want.lower() not in have:
                    near = difflib.get_close_matches(want.lower(), have, 1, 0.5)
                    problems.append((n, f"{target}: no such heading" + (f", did you mean #{near[0]}?" if near else "")))
        for n, text_ in sorted(problems):
            print(f"{f.relative_to(root)}:{n}  {text_}")
        bad += len(problems)
    print(f"\n{len(files)} files, {inside} links inside the project, {bad} broken; {web} web links not opened")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
