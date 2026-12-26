#!/usr/bin/env python3
"""Bring two lists together although names are written differently: who is on both, who is missing, who paid how much.

  python match_lists.py members.xlsx guests.csv --on name
  python match_lists.py members.xlsx statement.csv --on name=text --inside --sum amount --owed fee --out result.xlsx

--on name        the column that both lists share; name=customer when it has another name in the second list; several with +, such as first+last=name
--inside         the value of the first list stands somewhere inside a longer text of the second one, such as the lines of a bank statement
--sum amount     adds up this column of the second list for every row of the first one; --owed fee compares the sum with a column of the first list
Reads Excel, OpenDocument and CSV files.
"""
import argparse
import re
import sys
import unicodedata
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from difflib import SequenceMatcher
from functools import lru_cache
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from figures import decimal_comma, number
from files import save, table

TITLES = set("mr mrs ms miss dr prof herr frau hr fr sr sra srta don dona m mme mlle sig sigra dhr mevr pan pani mgr ing gmbh ltd inc llc co corp ag kg srl sarl sa sas bv nv oy ab as spa plc pty".split())
SAME = str.maketrans({"ß": "ss", "ı": "i", "ø": "o", "đ": "d", "ł": "l", "æ": "ae", "œ": "oe", "ð": "d", "þ": "th", "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ی": "ي", "ة": "ه", "ک": "ك", "ё": "е"})


def words(text):
    """The words of a cell in one spelling: small, without accents, titles and signs. A phone number becomes its last nine digits."""
    text = "".join(str(int(c)) if c.isdecimal() else c for c in unicodedata.normalize("NFKD", text.casefold().translate(SAME)))
    text = "".join(c for c in text if not unicodedata.combining(c) and c not in "\u0640'’`´").translate(SAME)
    if re.fullmatch(r"[\s+()./\d-]{7,}", text) and len(re.sub(r"\D", "", text)) >= 7:
        return [re.sub(r"\D", "", text)[-9:]]
    if re.fullmatch(r"\S+@\S+", text.strip()):
        return [text.strip()]
    found = re.findall(r"[^\W_]+", text)
    return [w for w in found if w not in TITLES] or found


def alike(a, b):
    """0 to 1 for two lists of words, in any order: Ana Silva and Silva, Anna."""
    if not a or not b:
        return 0.0
    if sorted(a) == sorted(b):
        return 1.0
    short, long = sorted((a, b), key=lambda x: (len(x), len("".join(x))))
    left, total, size = list(long), 0.0, 0
    for w in sorted(short, key=len, reverse=True):
        best = max(left, key=lambda x: near(w, x), default="")
        score = near(w, best) if best else 0
        total, size = total + score * len(w), size + len(w)
        if best and score > 0.5:
            left.remove(best)
    rest = sum(len(w) for w in left)
    whole = SequenceMatcher(None, "".join(sorted(a)), "".join(sorted(b)), autojunk=False).ratio()
    return max(total / size * (1 - 0.35 * rest / (size + rest)), whole) if size else 0.0


@lru_cache(maxsize=1_000_000)
def near(a, b):
    """0 to 1 for two words. J is close to John, and one wrong letter in a long word matters less than in a short one."""
    if a == b:
        return 1.0
    if a.isdigit() or b.isdigit():
        return 0.0  # 12 and 13 are different things, not a typing mistake
    if min(len(a), len(b)) == 1:
        return 0.75 if a[0] == b[0] else 0.0
    m = SequenceMatcher(None, a, b, autojunk=False)
    return m.ratio() if m.real_quick_ratio() > 0.5 and m.quick_ratio() > 0.5 else 0.0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("first")
    p.add_argument("second")
    p.add_argument("--on", required=True)
    p.add_argument("--inside", action="store_true")
    p.add_argument("--sum", help="a column of numbers in the second list")
    p.add_argument("--owed", help="a column of numbers in the first list")
    p.add_argument("--likely", type=float, default=0.85, help="from which likeness (0 to 1) a pair is named as likely")
    p.add_argument("--out", help="save the first list with everything that was found, as .xlsx or .csv")
    p.add_argument("--top", type=int, default=30, help="lines to print of each kind")
    a = p.parse_args()
    left, right = table(a.first), table(a.second)

    def columns(names, t, path):
        out = [next((c for c in t.columns if c.casefold() == n.strip().casefold()), None) for n in names.split("+")]
        if None in out:
            sys.exit(f"error: {path} has no column {names.split('+')[out.index(None)].strip()}. It has: {', '.join(t.columns)}")
        return out
    one, _, two = a.on.partition("=")
    on = columns(one, left, a.first), columns(two or one, right, a.second)
    text = lambda r, cols: " ".join(r[c] for c in cols if r[c])
    amounts = {}
    for name, t, path, k in ((a.sum, right, a.second, "sum"), (a.owed, left, a.first, "owed")):
        if name:
            [c] = columns(name, t, path)
            a.sum = c if k == "sum" else a.sum
            comma, amounts[k] = decimal_comma([r[c] for _, r in t], t.mark), []
            for n, r in t:
                try:
                    amounts[k].append(number(r[c], comma) if r[c] else Decimal(0))
                except InvalidOperation:
                    sys.exit(f"error: {path} line {n}: cannot read {r[c]!r} in {c} as a number")
    mine, theirs = [words(text(r, on[0])) for _, r in left], [words(text(r, on[1])) for _, r in right]
    where, pairs = defaultdict(set), defaultdict(list)  # word of the second list: its rows; row of the second list: [(likeness, row of the first list)]
    for j, w in enumerate(theirs):
        for x in w:
            where[x].add(j)
            for k in range(len(x) - 1):
                where["~" + x[k:k + 2]].add(j)
    exact = defaultdict(list)
    for j, w in enumerate(theirs):
        exact[" ".join(sorted(w))].append(j)
    for i, w in enumerate(mine):
        if not w:
            continue
        same = " ".join(sorted(w))
        if same in exact and not a.inside:
            for j in exact[same]:
                pairs[j].append((1.0, i))
            continue
        votes = defaultdict(float)
        for x in set(w):
            for j in where.get(x, ()):
                votes[j] += 4 * len(x)
            for k in range(len(x) - 1):
                for j in where.get("~" + x[k:k + 2], ()):
                    votes[j] += 1
        for j in sorted(votes, key=votes.get, reverse=True)[:40]:
            if a.inside:
                parts = [max((near(x, y) for y in theirs[j]), default=0) for x in w]
                score = 1.0 if all(s == 1 for s in parts) or len(same) > 4 and "".join(w) in "".join(theirs[j]) else sum(s * len(x) for s, x in zip(parts, w)) / sum(map(len, w)) if min(parts) >= 0.7 else 0
            else:
                score = alike(w, theirs[j])
            if score >= a.likely:
                pairs[j].append((round(score, 3), i))
    hits, doubtful = defaultdict(list), []  # every row of the second list belongs to the best row of the first one
    for j, found in pairs.items():
        found.sort(key=lambda x: (-x[0], -len("".join(mine[x[1]])), x[1]))
        best = [x for x in found if x[0] == found[0][0] and len("".join(mine[x[1]])) == len("".join(mine[found[0][1]]))]
        if len({" ".join(sorted(mine[i])) for _, i in best}) > 1:
            doubtful.append((j, [i for _, i in best]))
        else:
            hits[found[0][1]].append((found[0][0], j))
    twice = defaultdict(list)
    for i, w in enumerate(mine):
        if w:
            twice[" ".join(sorted(w))].append(i)
    sure, likely, none = [], [], []
    for i in range(len(left)):
        group = twice.get(" ".join(sorted(mine[i])), [i])
        got = hits.get(i) or (hits.get(group[0]) if len(group) > 1 else None)
        (none if not got else sure if min(s for s, _ in got) == 1 else likely).append(i)
    used = {j for got in hits.values() for _, j in got} | {j for j, _ in doubtful}
    alone = [j for j in range(len(right)) if j not in used]
    name = lambda i: f"line {left[i][0]}: {text(left[i][1], on[0]) or '(empty)'}"
    other = lambda j: f"line {right[j][0]}: {text(right[j][1], on[1])[:70] or '(empty)'}"
    print(f"{len(left)} rows in {a.first}: {len(sure)} found, {len(likely)} likely, {len(none)} not found. {len(right)} rows in {a.second}: {len(alone)} belong to nobody" + (f", {len(doubtful)} fit several" if doubtful else ""))

    def say(title, items):
        if items:
            print(f"\n{title}:", *(f"  {x}" for x in items[:a.top]), *([f"  ... and {len(items) - a.top} more"] if len(items) > a.top else []), sep="\n")
    say("likely the same, let a person look", [f"{name(i)}  ~  {'; '.join(f'{other(j)} ({s:.0%})' for s, j in hits[i][:3])}" for i in likely if hits.get(i)])
    say(f"not in {a.second}", [name(i) for i in none])
    say("fits several rows, not counted", [f"{other(j)}  ->  {' or '.join(text(left[i][1], on[0]) for i in rows[:4])}" for j, rows in doubtful])
    say(f"only in {a.second}", [other(j) for j in alone])
    doubles = [g for g in twice.values() if len(g) > 1]
    say(f"twice in {a.first}", [", ".join(name(i) for i in g[:4]) for g in doubles])
    paid = {i: sum((amounts["sum"][j] for _, j in hits.get(i, ())), Decimal(0)) for i in range(len(left))} if a.sum else {}
    if a.sum:
        lost = sum((amounts["sum"][j] for j in alone), Decimal(0)) + sum((amounts["sum"][j] for j, _ in doubtful), Decimal(0))
        print(f"\n{a.sum}: {sum(paid.values()):,} for the first list, {lost:,} for nobody, {sum(amounts['sum']):,} in all")
        if a.owed:
            gap = {i: amounts["owed"][i] - paid[i] for i in range(len(left))}
            say("still to pay", [f"{name(i)}  {gap[i]:,} of {amounts['owed'][i]:,}" for i in sorted(gap, key=gap.get, reverse=True) if gap[i] > 0])
            say("paid too much", [f"{name(i)}  {-gap[i]:,}" for i in gap if gap[i] < 0])
    if a.out:
        extra = [c for c in right.columns if c not in on[1]] if not a.sum else []
        rows = []
        for i, (_, r) in enumerate(left):
            got = hits.get(i, [])
            state = "yes" if i in set(sure) else "likely" if i in set(likely) else "no"
            line = [*r.values(), state, "; ".join(text(right[j][1], on[1]) for _, j in got), len(got)]
            rows.append(line + ([paid[i]] + ([gap[i]] if a.owed else []) if a.sum else ["; ".join(dict.fromkeys(right[j][1][c] for _, j in got if right[j][1][c])) for c in extra]))
        save(a.out, [[*left.columns, "found", f"in {Path(a.second).stem}", "times", *([a.sum] + ["still to pay"] * bool(a.owed) if a.sum else extra)], *rows], "Result")
        print(f"\nsaved in {a.out}")
    sys.exit(1 if none or likely or doubtful else 0)


if __name__ == "__main__":
    main()
