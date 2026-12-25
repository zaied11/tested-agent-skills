#!/usr/bin/env python3
"""Test a regular expression against examples and look for patterns that hang.

  python regex_test.py '^\\d{4}-\\d{2}$' --yes 2026-12 1999-01 --no 26-12 2026-1
  python regex_test.py 'PATTERN' --cases cases.txt --flags i
"""
import argparse
import json
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
FLAGS = {"i": re.I, "m": re.M, "s": re.S, "x": re.X}
# Runs in a separate process, because a hanging pattern cannot be stopped from inside.
PROBE = """
import json, re, sys, time
pattern, flags, seeds = json.loads(sys.stdin.read())
rx, tail = re.compile(pattern, flags), ["", "!", "\\x00", "\\n!"]
tried = set()
for seed in seeds:
    for size in (1, 2, 3):
        for i in range(max(len(seed) - size + 1, 0)):
            unit, before = seed[i:i + size], seed[:i]
            for end in tail:
                if (unit, before, end) in tried:
                    continue
                tried.add((unit, before, end))
                for n in (8, 14, 20, 26, 32, 2000):
                    text = before + unit * n + end
                    print(json.dumps([unit, n]), flush=True)
                    t = time.perf_counter()
                    rx.search(text)
                    if time.perf_counter() - t > 0.4:
                        print("SLOW", flush=True)
                        sys.exit()
print("FINE", flush=True)
"""


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("pattern")
    p.add_argument("--yes", nargs="*", default=[], help="texts that must match")
    p.add_argument("--no", nargs="*", default=[], help="texts that must not match")
    p.add_argument("--cases", help="a file with lines '+ text' and '- text'")
    p.add_argument("--flags", default="", help="any of i, m, s, x")
    a = p.parse_args()
    try:
        flags = sum(FLAGS[f] for f in set(a.flags))
        rx = re.compile(a.pattern, flags)
    except KeyError:
        sys.exit("error: the flags are i, m, s and x")
    except re.error as e:
        sys.exit(f"error: the pattern is not valid at position {e.pos}: {e.msg}\n  {a.pattern}\n  {' ' * (e.pos or 0)}^")
    yes, no = list(a.yes), list(a.no)
    if a.cases:
        for line in open(a.cases, encoding="utf-8-sig").read().splitlines():
            if line[:2] in ("+ ", "- "):
                (yes if line[0] == "+" else no).append(line[2:])
    if not yes and not no:
        sys.exit("error: give examples with --yes and --no")
    wrong = 0
    for text, want in [(t, True) for t in yes] + [(t, False) for t in no]:
        m = rx.search(text)
        ok = bool(m) == want
        wrong += not ok
        detail = ""
        if m:
            detail = "matches" + ("" if m[0] == text else f" only {m[0]!r}")
            groups = {**{str(i): g for i, g in enumerate(m.groups(), 1)}, **m.groupdict()}
            if groups:
                detail += "  groups: " + ", ".join(f"{k}={v!r}" for k, v in groups.items())
        print(f"{'ok   ' if ok else 'WRONG'} {'+' if want else '-'} {text!r}: {detail or 'no match'}")
    letters = dict.fromkeys(re.findall(r"[^\W_]", re.sub(r"\\.|\(\?P?<\w+>", "", a.pattern)))
    seeds = [t[:60] for t in (yes + no) if t][:12] + ["aaaa", "1111", "a a ", "a.a.", "a,a,"] + [c * 4 for c in letters][:12]
    last, slow = None, False
    try:
        r = subprocess.run([sys.executable, "-c", PROBE], input=json.dumps([a.pattern, int(flags), seeds]), capture_output=True, text=True, timeout=12)
        out = r.stdout.splitlines()
        slow = bool(out) and out[-1] == "SLOW"
    except subprocess.TimeoutExpired as e:
        out = (e.stdout.decode() if isinstance(e.stdout, bytes) else e.stdout or "").splitlines()
        slow = bool(out) and json.loads(out[-1])[1] <= 2000 if out and out[-1].startswith("[") else False
    if slow:
        last = next(json.loads(x) for x in reversed(out) if x.startswith("["))
        print(f"\nSLOW  the text {last[0]!r} repeated {last[1]} times keeps this pattern busy. A stranger could freeze a server with it.")
    tips, pat = [], a.pattern
    longer = next((t for t in yes if rx.search(t) and rx.search(f"#{t}#")), None)
    if longer:
        tips.append(f"not anchored: '#{longer}#' matches too. Use ^ and $ when the whole text must fit.")
    if re.search(r"(?<!\\)\\d", pat):
        tips.append("\\d in Python also accepts digits such as \u0663; in JavaScript and Dart it does not. Write [0-9] to be the same everywhere.")
    if re.search(r"(?<!\\)\\[wb]", pat):
        tips.append("\\w and \\b in JavaScript and Dart know only English letters, so words in Arabic or with accents behave differently there.")
    if "(?P<" in pat:
        tips.append("named groups are written (?<name>...) in JavaScript and Dart, not (?P<name>...).")
    if re.search(r"\\[AZ]", pat):
        tips.append("\\A and \\Z do not exist in JavaScript and Dart; use ^ and $ without the m flag.")
    if re.search(r"(?<!\\)(?:\\\\)*\$$", pat) and not flags & re.M:
        tips.append("in Python $ also matches before a line break at the end; use \\Z or fullmatch for input from strangers.")
    if re.search(r"(?<![\\\[])\.(?![*+?{])\w{2,4}(?:\$|\)|$)", pat):
        tips.append("an unescaped point matches any character; write \\. for a real point.")
    for t in tips:
        print(f"tip   {t}")
    print(f"\n{len(yes) + len(no)} examples, {wrong} wrong" + (", and the pattern can hang" if slow else ""))
    sys.exit(1 if wrong or slow else 0)


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
