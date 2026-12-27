#!/usr/bin/env python3
"""Find invisible and look-alike characters.

  python scan_hidden.py FILE_OR_FOLDER              code, text, Word and OpenDocument files
  python scan_hidden.py file.txt --clean clean.txt
  python scan_hidden.py letter.docx --clean clean.docx
"""
import argparse
import re
import sys
import unicodedata
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from files import edit_word, read

SKIP = {".git", "node_modules", "venv", ".venv", "build", "dist", ".dart_tool", "__pycache__", "target"}
REORDER = dict(zip("\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069", "LRE RLE PDF LRO RLO LRI RLI FSI PDI".split()))
NOTHING = "\u200b\u2060\u00ad\u180e\u2061\u2062\u2063\u2064\ufeff"
SPACES = "\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u202f\u205f\u3000\u2028\u2029\u0085"
JOINERS, MARKS = "\u200c\u200d", "\u200e\u200f\u061c"
rtl = lambda c: unicodedata.bidirectional(c) in ("R", "AL", "AN")
# letters of one alphabet that look like letters of another; a word with a mix is only suspicious when every odd one is among these
TWINS = set("аеорсухіјѕһԁԛԝАВЕКМНОРСТУХІЈЅЗԌԚԜҮҺ" "οανρυικχΑΒΕΖΗΙΚΜΝΟΡΤΥΧ" "aceopxyijshdqwuvABCEHIJKMNOPSTXYZ")
CJK = re.compile("[\u3000-\u30ff\u3400-\u9fff\uac00-\ud7af\uff00-\uffef]")
NO_SPACES = re.compile("[\u0e00-\u0eff\u1000-\u109f\u1780-\u17ff\u1950-\u19df]")  # Thai, Lao, Burmese and Khmer mark words with U+200B


def alphabet(c):
    name = unicodedata.name(c, "")
    return next((s for s in ("LATIN", "CYRILLIC", "GREEK", "ARMENIAN", "CHEROKEE") if name.startswith(s)), None)


def scan(text):
    """(position, kind, message) for every suspicious character."""
    out, code = [], lambda c: f"U+{ord(c):04X} {unicodedata.name(c, 'unnamed')}"
    for m in re.finditer(f"[{''.join(REORDER)}{NOTHING}{SPACES}{JOINERS}{MARKS}\u115f\u1160\u3164\uffa0]|[\U000e0000-\U000e007f]|[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", text):
        c, i = m[0], m.start()
        near = text[max(i - 1, 0):i] + text[i + 1:i + 2]
        around = text[max(i - 12, 0):i + 13]
        if c in REORDER:
            out.append((i, "DANGER", f"{code(c)} changes the order of the text on screen"))
        elif ord(c) >= 0xE0000:
            if not re.search("\U0001f3f4", text[max(i - 8, 0):i]):
                out.append((i, "DANGER", f"{code(c)} is an invisible tag; hidden text can be written with it"))
        elif c in JOINERS:
            if not any(ord(x) > 0x2190 or unicodedata.category(x) in ("Mn", "Mc", "So", "Sk") or rtl(x) or 0x0900 <= ord(x) <= 0x0DFF for x in near):
                out.append((i, "odd", f"{code(c)} between letters that do not need it"))
        elif c in MARKS:
            if not any(rtl(x) for x in around if x not in MARKS):  # a mark is right-to-left itself
                out.append((i, "odd", f"{code(c)} in a text without right-to-left letters"))
        elif c == "\ufeff" and i == 0:
            continue
        elif c in "\u115f\u1160\u3164\uffa0":
            out.append((i, "DANGER", f"{code(c)} looks empty but counts as a letter in code"))
        elif c == "\u200b" and NO_SPACES.search(near) or c == "\u3000" and CJK.search(near):
            continue
        elif c in "\u00a0\u202f" and (re.match(r"[:;!?»%€$£°]", text[i + 1:i + 2]) or text[i - 1:i] in "«№§" and i or text[i - 1:i].isdigit() and text[i + 1:i + 2].isalnum()):
            continue  # French signs, and a number with its unit or its thousands, belong together
        else:
            out.append((i, "odd", code(c) + (" (a space that is not a normal space)" if c in SPACES else "")))
    for m in re.finditer(r"[^\W\d_]{2,}", text):
        kinds = {}
        for k, c in enumerate(m[0]):
            if s := alphabet(c):
                kinds.setdefault(s, []).append(k)
        if len(kinds) > 1 and "\u00b5" not in m[0]:
            few = min(kinds, key=lambda s: len(kinds[s]))
            if not all(m[0][k] in TWINS for k in kinds[few]):
                continue  # everyday words such as SMSка, PDFы or Δt show their mix openly
            c = m[0][kinds[few][0]]
            out.append((m.start() + kinds[few][0], "DANGER", f"{code(c)} hides in the word {m[0]!r}"))
    return sorted(out)


def cleaned(text, hits=None):
    """The text without the odd characters; the dangerous ones stay for a person."""
    spots = {i for i, k, _ in (scan(text) if hits is None else hits) if k == "odd"}
    return "".join((" " if c in SPACES and c not in "\u2028\u2029\u0085" else "\n" if c in "\u2028\u2029\u0085" else "") if i in spots else c for i, c in enumerate(text))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("path", type=Path)
    p.add_argument("--clean", metavar="NEW_FILE", help="write a copy without the odd characters")
    a = p.parse_args()
    if not a.path.exists():
        sys.exit(f"error: {a.path} does not exist")
    if a.clean and a.path.is_dir():
        sys.exit("error: --clean works on one file")
    files = [f for f in sorted(a.path.rglob("*")) if f.is_file() and not SKIP & set(f.relative_to(a.path).parts)] if a.path.is_dir() else [a.path]
    seen = danger = odd = 0
    for f in files:
        document = f.suffix.lower() in (".docx", ".odt")
        raw = b"" if document else f.read_bytes() if f.stat().st_size < 20_000_000 else b"\0"
        try:
            if b"\0" in raw[:4096] and raw[:2] not in (b"\xff\xfe", b"\xfe\xff"):
                raise ValueError
            text = read(str(f)) if document else raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8")
        except ValueError:
            continue
        seen += 1
        hits = scan(text)
        for i, kind, message in hits[:50]:
            line = text.count("\n", 0, i) + 1
            print(f"{kind:6} {f}:{line}:{i - text.rfind(chr(10), 0, i)}  {message}")
        if len(hits) > 50:
            print(f"       {f}: and {len(hits) - 50} more")
        danger += sum(k == "DANGER" for _, k, _ in hits)
        odd += sum(k == "odd" for _, k, _ in hits)
        if a.clean:
            if a.clean.lower().endswith(".docx"):
                if edit_word(str(f), a.clean, cleaned) is None:
                    sys.exit("error: only a Word file can become a Word file")
            else:
                with open(a.clean, "w", encoding="utf-8", newline="") as new:
                    new.write(cleaned(text, hits))
            print(f"\nwritten to {a.clean}: {sum(k == 'odd' for _, k, _ in hits)} characters removed or replaced")
    print(f"\n{seen} text files, {danger} dangerous and {odd} odd characters")
    sys.exit(1 if danger or odd else 0)


if __name__ == "__main__":
    main()
