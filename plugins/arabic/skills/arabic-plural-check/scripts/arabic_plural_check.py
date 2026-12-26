#!/usr/bin/env python3
"""Find Arabic plural messages that say the wrong thing for some numbers.

  python arabic_plural_check.py PATH          PATH is app_ar.arb, ar.json, or the folder that holds it
  python arabic_plural_check.py PATH --json   machine-readable output

Reads Flutter .arb files and JSON with ICU or i18next plurals. Never changes a file. Exit code: 0 clean,
1 problems found, 2 usage problem. Needs Python 3.9+, no packages, no network.
"""
import argparse
import json
import re
import sys
from pathlib import Path

FORMS = {"one": "1", "two": "2", "few": "3-10", "many": "11-99"}
SAMPLE = {"one": 1, "two": 2, "few": 5, "many": 11}
SKIP_DIRS = {"build", "node_modules", ".dart_tool", ".git"}
ARABIC = re.compile("[\u0621-\u064A]")


def closing(text, i):
    """Offset of the } that closes the { at i, or -1."""
    depth = 0
    for j in range(i, len(text)):
        depth += {"{": 1, "}": -1}.get(text[j], 0)
        if depth == 0:
            return j
    return -1


def plurals(message):
    """Yield (variable, {form: text}) for each {count, plural, ...} in a message."""
    for m in re.finditer(r"\{\s*([\w.]+)\s*,\s*plural\s*,", message):
        end, cases, i = closing(message, m.start()), {}, m.end()
        while end > 0:
            case = re.compile(r"\s*(?:offset:\d+\s*)?(=\d+|\w+)\s*\{").match(message, i, end)
            stop = closing(message, case.end() - 1) if case else -1
            if stop < 0:
                break
            name = {"=0": "zero", "=1": "one", "=2": "two"}.get(case.group(1), case.group(1))
            cases[name], i = message[case.end():stop], stop + 1
        if cases:
            yield m.group(1), cases


def problem(key, variable, cases):
    missing = [f for f in FORMS if f not in cases]
    other = cases.get("other", "")
    if not missing or (set(cases) == {"other"} and not ARABIC.search(re.sub(r"\{[^{}]*\}", "", other))):
        return None
    count = r"\{\{?\s*" + re.escape(variable) + r"\s*(?:,[^{}]*)?\}\}?"
    reads = {SAMPLE[f]: re.sub(count + "|#", str(SAMPLE[f]), other).strip() for f in missing} if other else {}
    return {"key": key, "missing": missing, "people_read": reads}


def messages(node, prefix=""):
    for key, value in node.items():
        if key.startswith("@"):
            continue  # notes for translators, not messages
        if isinstance(value, dict):
            yield from messages(value, f"{prefix}{key}.")
        elif isinstance(value, str):
            yield prefix + key, value


def check(data):
    texts = dict(messages(data))
    found = [problem(key, *p) for key, text in texts.items() for p in plurals(text)]
    for key in texts:  # i18next: item_one, item_other
        base, _, tail = key.rpartition("_")
        if tail == "other" and f"{base}_one" in texts:
            found.append(problem(base, "count", {f: texts[f"{base}_{f}"] for f in ("zero", *FORMS, "other")
                                                 if f"{base}_{f}" in texts}))
    return [f for f in found if f]


def arabic_files(root):
    if root.is_file():
        return [root]
    return [p for p in sorted(root.rglob("*")) if p.suffix in (".arb", ".json") and not SKIP_DIRS & set(p.parts)
            and (re.search(r"(^|[_\-.])ar$", p.stem) or p.parent.name == "ar")]


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("path")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    root = Path(a.path)
    files = arabic_files(root) if root.exists() else []
    if not files:
        print(f"no Arabic .arb or .json file found at {root}", file=sys.stderr)
        return 2
    results = []
    for path in files:
        try:
            data = json.loads(path.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as e:
            print(f"cannot read {path}: {e}", file=sys.stderr)
            return 2
        results += [{"file": path.name, **f} for f in check(data if isinstance(data, dict) else {})]
    if a.json:
        print(json.dumps({"files": len(files), "problems": results}, ensure_ascii=False, indent=2))
        return 1 if results else 0
    for r in results:
        print(f"{r['key']}  ({r['file']})\n    missing: " + ", ".join(f"{f} ({FORMS[f]})" for f in r["missing"]))
        for text in r["people_read"].values():
            print(f"    people read: {text}")
    print(f"\n{len(results)} incomplete plurals." if results else "Every plural has the forms Arabic needs.")
    return 1 if results else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
