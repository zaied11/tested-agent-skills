#!/usr/bin/env python3
"""Compare the citations in a paper with its list of references.

  python check_citations.py paper.docx        (also .md and .txt)
"""
import argparse
import re
import sys
import zipfile
from xml.etree import ElementTree

sys.stdout.reconfigure(encoding="utf-8")
HEAD = re.compile(r"^\s*(?:#+\s*)?(?:\d+\.?\s*)?\**(references|reference list|bibliography|works cited|literature|literatur|literaturverzeichnis|"
                  r"références|bibliographie|referencias|bibliografía|المراجع|قائمة المراجع|المصادر|المصادر والمراجع)\**\s*:?\s*$", re.I)
YEAR = r"(?:1[6-9]|20)\d\d[a-z]?|n\.d\.|in press"
NAME = r"[^\W\d_][\w'’\-]*"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def read(path):
    if path.lower().endswith(".docx"):
        try:
            root = ElementTree.fromstring(zipfile.ZipFile(path).read("word/document.xml"))
        except (zipfile.BadZipFile, KeyError, ElementTree.ParseError):
            sys.exit(f"error: {path} is not a readable Word file. An old .doc must be saved as .docx first")
        return ["".join(t.text or "" if t.tag == W + "t" else " " for t in p.iter() if t.tag in (W + "t", W + "tab", W + "br")) for p in root.iter(W + "p")]
    return open(path, encoding="utf-8-sig").read().splitlines()


def norm(name):
    return re.sub(r"[^\w]", "", re.sub(r"['’]s$", "", name.strip().lower()))


def entries(lines):
    """One string per reference, joining wrapped lines."""
    out = []
    for line in lines:
        if not line.strip():
            out.append("")
        elif not out or not out[-1] or re.match(rf"\s*(?:[-*•]\s|\[\d+\]|\d+[.)]\s|{NAME}(?: {NAME}){{0,2}}, )", line) or re.search(YEAR, out[-1]) and re.match(rf"\s*[A-Z\u0600-\u06ff].*\(?(?:{YEAR})", line):
            out.append(line.strip())
        else:
            out[-1] += " " + line.strip()
    return [x for x in out if x]


def first_name(text):
    """The first author of a citation or an entry: a surname, or the name of an organization."""
    text = re.sub(r"^\s*(?:see also|see|e\.g\.,?|cf\.|i\.e\.,?|for example,?|as cited in)\s+", "", text, flags=re.I)
    return norm(re.split(r",| & | and | et al| und | et | y | وآخرون|;|\(", text)[0].rstrip(". "))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    a = p.parse_args()
    lines = read(a.file)
    at = next((i for i in range(len(lines) - 1, -1, -1) if HEAD.match(lines[i])), None)
    if at is None:
        sys.exit("error: no heading such as References, Bibliography or المراجع on a line of its own")
    end = next((i for i in range(at + 1, len(lines)) if re.match(r"\s*(#+\s*)?(appendix|annex|الملاحق|anhang)\b", lines[i], re.I)), len(lines))
    body, refs, found = "\n".join(lines[:at]), entries(lines[at + 1:end]), []
    numbered = {int(m[1] or m[2]): r for r in refs if (m := re.match(r"\s*(?:\[(\d+)\]|(\d+)[.)]\s)", r))}
    marks = [m for m in re.finditer(r"\[(\d+(?:\s*[-–,;]\s*\d+)*)\]", body)]
    if numbered and marks:
        cited = []
        for m in marks:
            for part in re.split(r"[,;]", m[1]):
                ends = [int(x) for x in re.findall(r"\d+", part)]
                cited += range(ends[0], ends[-1] + 1)
        order = list(dict.fromkeys(cited))
        found += [f"cited, not in the list: [{n}]" for n in sorted(set(order) - set(numbered))]
        found += [f"in the list, never cited: [{n}] {numbered[n][:80]}" for n in sorted(set(numbered) - set(order))]
        jump = next((n for i, n in enumerate(order, 1) if n != i), None)
        if jump and not found:
            found.append(f"order: numbers should follow their first appearance, but [{jump}] comes too early or too late")
        total = len(order)
    else:
        listed, twice = {}, set()
        for r in refs:
            text = re.sub(r"^\s*(?:[-*•]\s|\[\d+\]|\d+[.)]\s)\s*", "", r)
            y = re.search(YEAR, text)
            k = (first_name(re.split(rf"\.?\s*\(?(?:{YEAR})", text)[0]), y[0] if y else "")
            if k in listed:
                twice.add(k)
            listed.setdefault(k, text)
        cited = {}
        for m in re.finditer(rf"\(([^()]*?\b(?:{YEAR})[^()]*)\)", body):
            before = re.search(rf"({NAME}(?:(?: et al\.?|,? (?:and|&|und|et|y) {NAME}| {NAME}){{0,3}}))\s*$", body[:m.start()])
            for i, piece in enumerate(m[1].split(";")):
                years = re.findall(YEAR, piece)
                who = re.split(rf",?\s*(?:{YEAR})", piece)[0].strip()
                if years and not re.search(r"[^\W\d_]", who) and before and not i:
                    words = before[1]
                    options = [first_name(words)] + [first_name(w) for w in (" ".join(words.split()[j:]) for j in range(1, len(words.split())))]
                    who = next((o for o in options if any(o == k[0] for k in listed)), first_name(words.split()[-1] if "et al" not in words and " and " not in words and "&" not in words else words))
                elif years and re.search(r"[^\W\d_]", who):
                    who = first_name(who)
                else:
                    continue
                for y in years:
                    if who and len(who) > 1:
                        cited.setdefault((who, y), piece.strip() if not before or i or re.search(r"[^\W\d_]", piece.split(y)[0]) else f"{who.title()} ({y})")
        missing, unused = [k for k in cited if k not in listed], [k for k in listed if k not in cited]
        for k in list(missing):
            other = next((u for u in unused if u[0] == k[0]), None)
            if other:
                found.append(f"different year: the text says {cited[k]}, the list has {listed[other][:70]}")
                missing.remove(k)
                unused.remove(other)
        found += [f"cited, not in the list: {cited[k]}" for k in missing]
        found += [f"in the list, never cited: {listed[k][:90]}" for k in unused]
        found += [f"twice in the list: {listed[k][:90]}" for k in twice]
        total = len(cited)
    print(f"{total} different citations in the text, {len(refs)} entries in the list\n")
    print("\n".join(found) if found else "Every citation has an entry, and every entry is cited.")
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
