#!/usr/bin/env python3
"""Clean Arabic text without changing its words.

  python clean_ar.py text.txt                      show what would change
  python clean_ar.py text.txt -o clean.txt --digits western
  python clean_ar.py letter.docx -o clean.docx     a Word file keeps its fonts, tables and pictures

Reads text in any encoding, Word, OpenDocument, web pages and PDF.
"""
import argparse
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from files import edit_word, read

AR = "\u0621-\u063a\u0641-\u064a\u066e-\u06d3\u06d5\u06fa-\u06fc"
MARK = "\u064b-\u065f\u0670\u06d6-\u06ed"
KEEP = re.compile(r"`[^`\n]*`|(?:https?://|www\.)[^\s\u0600-\u06ff]+|[\w.+-]{1,64}@[\w-]+(?:\.[\w-]+)+|<[^>\n]+>|\{[^}\n]*\}"
                  rf"|(?<![{AR}{MARK}\ufb50-\ufefc])[وف]?(?:ال|لل|بال|كال|[لبك])\u0640(?=[ \u00a0]?[A-Za-z0-9٠-٩«\"(])")  # as in لـ Claude
WEST, EAST, PERSIAN = "0123456789", "٠١٢٣٤٥٦٧٨٩", "۰۱۲۳۴۵۶۷۸۹"
RULES = [
    ("joined the letter و to its word", rf"(?<![{AR}{MARK}])و [ \u00a0]*(?=[{AR}][{MARK}]*[{AR}])", "و"),
    ("removed stretched letters (tatweel)", rf"(?<=[{AR}{MARK}])\u0640+(?=[{AR}{MARK}])|(?<=[{AR}{MARK}])\u0640+(?![{AR}])(?<!ه\u0640)|(?<![{AR}{MARK}])\u0640+(?=[{AR}])", ""),
    ("comma , to ،", rf"(?<=[{AR}{MARK}»\")\]])[ ]*,(?!\d)", "،"),
    ("semicolon ; to ؛", rf"(?<=[{AR}{MARK}»\")\]])[ ]*;", "؛"),
    ("question mark ? to ؟", rf"(?<=[{AR}{MARK}»\")\]!])[ ]*\?", "؟"),
    ("removed a space before punctuation", rf"(?<=[{AR}{MARK}\d»)\]])[ \u00a0]+(?=[،؛؟!:.](?:\s|$|[{AR}]))", ""),
    ("added a space after punctuation", rf"(?<=[،؛؟])(?=[{AR}(«])", " "),
    ("removed doubled commas", r"،(?:\s*،)+", "،"),
    ("removed spaces inside brackets", rf"(?<=[(\[«])[ ]+(?=[{AR}\d])|(?<=[{AR}{MARK}\d.،؟!])[ ]+(?=[)\]»])", ""),
    ("removed repeated spaces", r"(?<=\S)[ \u00a0]{2,}(?=\S)", " "),
    ("removed spaces at the end of a line", r"(?<=\S)[ \t]+$", ""),
]


def letters(text):
    """Broken letters from a PDF become normal ones; signs such as ﷺ stay."""
    out, n = [], 0
    for c in text:
        if "\ufb50" <= c <= "\ufdcf" or "\ufe70" <= c <= "\ufefc":
            new = unicodedata.normalize("NFKC", c).strip()
            n += new != c
            out.append(new or c)
        else:
            out.append(c)
    return "".join(out), n


def clean(text, digits=None, harakat=True, markdown=False):
    """The new text and a count for each kind of change."""
    count, examples = Counter(), {}
    lines = []
    for number, line in enumerate(text.split("\n"), 1):
        if not re.search(r"[\u0600-\u06ff\ufb50-\ufdff\ufe70-\ufeff]", line):
            lines.append(line)
            continue
        kept = []
        line = KEEP.sub(lambda m: kept.append(m[0]) or f"\ue000{chr(0xE100 + len(kept) - 1)}", line)
        line, n = letters(line)
        if n:
            count["repaired letters copied from a PDF"] += n
        before = len(line)
        line = re.sub(r"[\u200b\u2060\ufeff\u00ad]", "", line)
        if len(line) < before:
            count["removed invisible characters"] += before - len(line)
        start = None
        while line != start:  # one repair can make room for the next
            start = line
            for label, rx, to in RULES:
                if markdown and "end of a line" in label:
                    continue
                m = re.search(rx, line)
                line, n = re.subn(rx, to, line)
                if n:
                    count[label] += n
                    examples.setdefault(label, (number, line[max(m.start() - 15, 0):m.start() + 15].strip()))
        if not harakat:
            line, n = re.subn(f"[{MARK}]", "", line)
            count["removed vowel marks"] += n
        if digits:
            to = WEST if digits == "western" else EAST
            new = line.translate({ord(c): to[i % 10] for i, c in enumerate(WEST + EAST + PERSIAN)})
            if digits == "western":
                new = re.sub(r"(?<=\d)٫(?=\d)", ".", re.sub(r"(?<=\d)٬(?=\d)", ",", new))
            count["changed digits"] += sum(x != y for x, y in zip(line, new))
            line = new
        lines.append(re.sub("\ue000(.)", lambda m: kept[ord(m[1]) - 0xE100], line))
    return "\n".join(lines), +count, examples


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("-o", "--out")
    p.add_argument("--digits", choices=("western", "arabic"))
    p.add_argument("--no-harakat", action="store_true", help="remove vowel marks")
    a = p.parse_args()
    if a.out and Path(a.out).resolve() == Path(a.file).resolve():
        sys.exit("error: give the clean copy another name, so that the original stays")
    text = read(a.file)
    new, count, examples = clean(text, a.digits, not a.no_harakat, a.file.lower().endswith(".md"))
    for label, n in count.most_common():
        where = f"   (line {examples[label][0]}: {examples[label][1]})" if label in examples else ""
        print(f"{n:5}  {label}{where}")
    if not count:
        print("nothing to clean")
    plain = KEEP.sub("", new)
    if not a.digits and re.search(f"[{EAST}]", plain) and re.search(r"\d", re.sub(f"[{EAST}{PERSIAN}]", "", plain)):
        print("note: both 123 and ١٢٣ are used; choose one with --digits")
    if a.out and a.out.lower().endswith(".docx"):
        changed = edit_word(a.file, a.out, lambda t: clean(t, a.digits, not a.no_harakat)[0])
        if changed is None:
            sys.exit("error: only a Word file can become a Word file. Write -o clean.txt")
        print(f"\n{changed} paragraphs changed, written to {a.out}")
    elif a.out:
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            f.write(new)
        print(f"\nwritten to {a.out}")
    sys.exit(0 if a.out or not count else 1)


if __name__ == "__main__":
    main()
