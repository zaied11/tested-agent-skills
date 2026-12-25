#!/usr/bin/env python3
"""List the words of a text that are worth learning, most frequent first.

  python mine_words.py article.txt --known known.txt --top 30
  python mine_words.py film.srt --csv words.csv
"""
import argparse
import csv
import re
import sys
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")
COMMON = set("""a about after again all also always am an and another any are aren't around as at away back be because been before being
but by came can can't come could couldn't day did didn't do does doesn't doing don't down each even every few first for from get
gets getting give go goes going gone gonna good got had hadn't has hasn't have haven't he he'd he'll he's her here here's hers him
his how i i'd i'll i'm i've if in into is isn't it it'll it's its just know last let let's like little long look made make man many
may me more most much must my never new next no not now of off oh ok okay old on one only or other our out over own people put
right said same say says see she she'd she'll she's should shouldn't so some still such take tell than that that'll that's the
their them then there there's these they they'd they'll they're they've thing things think this those three through time to too
two under up us very want was wasn't way we we'd we'll we're we've well went were weren't what what's when where which while who
who's why will with won't work would wouldn't year years yes yet you you'd you'll you're you've your yours""".split())
WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*")


def base_forms(w):
    """Likely English base forms, best first."""
    out = []
    if w.endswith("ies") and len(w) > 4:
        out.append(w[:-3] + "y")
    if w.endswith("ied") and len(w) > 4:
        out.append(w[:-3] + "y")
    for end in ("ing", "ed", "es", "s"):
        if w.endswith(end) and len(w) - len(end) >= 3:
            stem = w[:-len(end)]
            if end in ("ing", "ed") and stem[-1] == stem[-2]:
                out.append(stem[:-1])
            out += [stem, stem + "e"] if end != "s" else [stem]
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("--known", help="file with one known word per line")
    p.add_argument("--top", type=int, default=30)
    p.add_argument("--csv", help="also write word, times, example")
    a = p.parse_args()
    text = open(a.file, encoding="utf-8-sig", errors="replace").read()
    if a.file.lower().endswith((".srt", ".vtt")):
        text = re.sub(r"(?m)^\s*(\d+|WEBVTT.*|.*-->.*)\s*$", "", text)
        text = re.sub(r"<[^>]+>|\{[^}]+\}", "", text)
        text = re.sub(r"\n(?=\s*\S)(?<![.!?…]\n)", " ", text)
    text = text.replace("’", "'")
    known = {w.strip().lower() for w in open(a.known, encoding="utf-8-sig") if w.strip()} if a.known else set()
    sentences = [re.sub(r"\s+", " ", s).strip() for s in re.split(r"(?<=[.!?…؟])\s+|\n{2,}", text)]
    count, names, lower, example = Counter(), Counter(), set(), defaultdict(list)
    for s in sentences:
        for i, m in enumerate(WORD.finditer(s)):
            w = m[0]
            if w[0].isupper() and w.lower() not in lower and i:
                names[w.lower()] += 1
            elif w[0].islower() or not w[0].isupper():
                lower.add(w.lower())
            count[w.lower()] += 1
            example[w.lower()].append(s)
    if not count:
        sys.exit("error: no words in the file")
    total, forms = sum(count.values()), defaultdict(list)
    for w in count:
        base = next((b for b in base_forms(w) if b in count or b in known or b in COMMON), w)
        forms[base].append(w)
    fresh, understood = [], 0
    for base, group in forms.items():
        times = sum(count[w] for w in group)
        if base in COMMON or base in known or any(w in known for w in group):
            understood += times
        elif all(w in names and w not in lower for w in group):
            understood += times
        elif len(base) > 2 or not base.isascii():
            options = {s for w in group for s in example[w]}
            best = min(options, key=lambda s: (not 5 <= len(s.split()) <= 18, abs(len(s.split()) - 9), s))
            fresh.append((times, base, sorted(set(group) - {base}), best))
    fresh.sort(key=lambda x: (-x[0], x[1]))
    print(f"{total} words in the text, {len(fresh)} different ones may be new. Known, common or names: {understood / total * 100:.0f}% of the text\n")
    for times, base, others, best in fresh[:a.top]:
        print(f"{base}{' (' + ', '.join(others) + ')' if others else ''} | {times}x | {best[:200]}")
    if a.csv:
        with open(a.csv, "w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows([["word", "times", "example"], *([b, t, s] for t, b, _, s in fresh[:a.top])])


if __name__ == "__main__":
    try:
        main()
    except (UnicodeDecodeError, csv.Error):
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
