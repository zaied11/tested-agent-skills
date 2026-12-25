#!/usr/bin/env python3
"""Check flashcards and write a file that Anki can import.

  python make_cards.py cards.txt -o deck.txt
  python make_cards.py words.csv -o deck.txt --both-ways

cards.txt: question | answer | tags          CSV: front, back, tags
"""
import argparse
import csv
import io
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
key = lambda s: re.sub(r"[\W_]+", " ", s.lower()).strip()


def read(path):
    text = open(path, encoding="utf-8-sig").read()
    if path.lower().endswith(".csv"):
        rows = list(csv.DictReader(io.StringIO(text, newline="")))
        if not rows or not {"front", "back"} <= set(rows[0]):
            sys.exit("error: the CSV needs the columns front and back (tags is optional)")
        return [(n, (r["front"] or "").strip(), (r["back"] or "").strip(), (r.get("tags") or "").strip()) for n, r in enumerate(rows, 2)]
    cards = []
    for n, line in enumerate(text.splitlines(), 1):
        if line.strip() and not line.startswith("#"):
            parts = [x.strip() for x in line.split("|")] + ["", ""]
            cards.append((n, parts[0], parts[1], parts[2]))
    return cards


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("-o", "--out", required=True)
    p.add_argument("--both-ways", action="store_true", help="also ask from the back to the front")
    a = p.parse_args()
    cards, good, broken, weak, seen = read(a.file), [], [], [], {}
    for n, front, back, tags in cards:
        if not front or not back:
            broken.append(f"line {n}: the {'question' if not front else 'answer'} is empty")
            continue
        if key(front) == key(back):
            broken.append(f"line {n}: question and answer are the same")
            continue
        k = key(front) or front
        if k in seen:
            same = key(seen[k][1]) == key(back)
            broken.append(f"line {n}: same question as line {seen[k][0]}" + ("" if same else " with a different answer"))
            continue
        seen[k] = (n, back)
        good.append((front, back, " ".join(re.split(r"[,;\s]+", tags))))
        words = len(back.split())
        items = len(re.split(r"[;\n]|,(?!\d)|،", back))
        if items > 3:
            weak.append(f"line {n}: the answer lists {items} things; make a card for each")
        elif words > 20:
            weak.append(f"line {n}: the answer has {words} words; split it")
        if re.fullmatch(r"(yes|no|true|false|نعم|لا|ja|nein|oui|non)\W*", back, re.I):
            weak.append(f"line {n}: the answer is only '{back}'; ask for the fact itself")
    if a.both_ways:
        good += [(b, f, t) for f, b, t in good]
    with open(a.out, "w", encoding="utf-8", newline="") as f:
        f.write("#separator:tab\n#html:false\n#columns:Front\tBack\tTags\n#tags column:3\n")
        csv.writer(f, delimiter="\t", lineterminator="\n").writerows(good)
    for title, items in (("left out", broken), ("worth improving", weak)):
        if items:
            print(f"{title}:", *(f"  {x}" for x in items), "", sep="\n")
    print(f"{len(good)} cards written to {a.out}")
    sys.exit(1 if broken or weak else 0)


if __name__ == "__main__":
    try:
        main()
    except (UnicodeDecodeError, csv.Error):
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
