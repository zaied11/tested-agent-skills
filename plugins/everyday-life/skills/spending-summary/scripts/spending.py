#!/usr/bin/env python3
"""Add up where the money went: every charge of a bank or card statement by category and month.

  python spending.py january.csv february.xlsx                                   shops and people with their totals, to sort them
  python spending.py january.csv february.xlsx --rules rules.txt --out summary.xlsx --items items.xlsx

rules.txt, one line each, the first one that fits counts:     netflix = Subscriptions       lidl, aldi = Food       savings account = -
The sign - leaves something out, such as money moved between own accounts. Budgets for a month: --budget "Food=400, Restaurants=100"
"""
import argparse
import re
import sys
import unicodedata
from collections import defaultdict
from datetime import timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from figures import WORD, number
from files import read, save
from statement import statements

OPEN, SKIP = "(not sorted yet)", "-"


def plain(text):
    """Small letters without accents, so that a rule for cafe finds Café."""
    text = unicodedata.normalize("NFKD", text.casefold().replace("ß", "ss").replace("ı", "i"))
    return " ".join(re.sub("[\u0300-\u036f]", "", text).split())


def shop(text):
    """The words of a statement line without numbers, as the name of the shop."""
    words = WORD.findall(re.sub(r"\S*\d\S*", " ", unicodedata.normalize("NFC", text))) or WORD.findall(text) or [text]
    return " ".join(words[:4]).casefold()


def fits(word, text):
    """Is the word of a rule in the text? It must begin where a word begins, so that aldi is not found in Rinaldi. Scripts without capitals attach
    small words or write no spaces, so there it may stand anywhere."""
    return word in text and (word[0].lower() == word[0].upper() or bool(re.search(rf"(?<![^\W_]){re.escape(word)}", text)))


def rules_in(path):
    """[(word, category)]"""
    out = []
    for n, line in enumerate(read(path).splitlines(), 1):
        line = line.split("#")[0].strip()
        if not line:
            continue
        words, sign, name = line.rpartition("=")
        if not sign or not name.strip() or not words.strip():
            sys.exit(f"error: line {n} of {path}: write it as   netflix = Subscriptions")
        out += [(plain(w), name.strip()) for w in words.split(",") if w.strip()]
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file", nargs="+")
    p.add_argument("--rules", help="a text file that says which words belong to which category")
    p.add_argument("--budget", default="", help='limits for a month, such as "Food=400, Restaurants=100"')
    p.add_argument("--out", help="save the table of categories and months as .xlsx or .csv")
    p.add_argument("--items", help="save every charge with its category as .xlsx or .csv")
    for k in ("date", "text", "amount"):
        p.add_argument(f"--{k}", help=f"name of the column with the {k}")
    p.add_argument("--month-first", action="store_true", default=None, help="dates are month/day/year")
    p.add_argument("--decimal", choices=[".", ","], help="the sign before the cents, when an amount was read wrong")
    p.add_argument("--encoding", help="only when letters come out wrong, such as cp1251")
    p.add_argument("--top", type=int, default=40, help="shops to list")
    a = p.parse_args()
    s = statements(a.file, vars(a), a.encoding, a.month_first, a.decimal)
    if not s.items:
        sys.exit("error: no charges with a date and an amount")
    rules = rules_in(a.rules) if a.rules else []
    sort = lambda text: next((name for word, name in rules if fits(word, text)), OPEN)
    items = sorted((d, t, v, sort(plain(t))) for d, t, v in s.items)
    kept, money = [x for x in items if x[3] != SKIP], lambda v: f"{v:,.2f}"
    first, last = min(d for d, *_ in items), max(d for d, *_ in items)
    months = sorted({f"{d:%Y-%m}" for d, *_ in kept})
    # The first and the last month are often not complete, and a half month must not look like saving.
    whole = [m for m in months if not (m == f"{first:%Y-%m}" and first.day > 7 or m == f"{last:%Y-%m}" and (last + timedelta(7)).month == last.month)] or months
    print(s.how)
    total, came = sum(x[2] for x in kept), sum((v for _, t, v in s.income if sort(plain(t)) != SKIP), Decimal(0))
    left_out = [x for x in items if x[3] == SKIP]
    print(f"{len(kept)} charges from {first} to {last}: {money(total)} spent" + (f", {money(came)} came in" if came else "") + (f"; left out {len(left_out)} charges of {money(sum(x[2] for x in left_out))}" if left_out else ""))
    if rules:
        table, count = defaultdict(lambda: defaultdict(Decimal)), defaultdict(int)
        for d, _, v, name in kept:
            table[name][f"{d:%Y-%m}"] += v
            count[name] += 1
        order = sorted(table, key=lambda c: (c == OPEN, -sum(table[c].values())))
        average = lambda c: sum(table[c][m] for m in whole) / len(whole)
        shown = months[-6:]
        print("\ncategory | " + " | ".join(shown) + " | all | share | a month")
        for c in order:
            print(f"{c} | " + " | ".join(money(table[c][m]) if table[c][m] else "-" for m in shown) + f" | {money(sum(table[c].values()))} | {sum(table[c].values()) / total * 100:.0f}% | {money(average(c))}")
        print("total | " + " | ".join(money(sum(table[c][m] for c in order)) for m in shown) + f" | {money(total)} | 100% | {money(sum(map(average, order)))}")
        assert sum(sum(r.values()) for r in table.values()) == total
        if len(whole) < len(months):
            print(f"\nnote: the average uses {len(whole)} complete months, because the first or the last one is cut off")
        limits = []
        for part in filter(None, (x.strip() for x in re.split(r"[,;](?=[^,;]*=)", a.budget))):
            name, _, v = part.partition("=")
            try:
                limits.append((next((c for c in order if c.casefold() == name.strip().casefold()), name.strip()), number(v)))
            except InvalidOperation:
                sys.exit(f"error: cannot read the budget {part!r}")
        for c, most in limits:
            over = [m for m in months if table[c][m] > most]
            print(f"budget {c} {money(most)}: " + (f"above it in {len(over)} of {len(months)} months, most in {max(over, key=lambda m: table[c][m])} ({money(max(table[c][m] for m in over))})" if over else "kept in every month") if c in order else f"budget {c}: no such category")
        if a.out:
            save(a.out, [["category", *months, "all", "charges", "a month"], *([c, *(table[c][m] or None for m in months), sum(table[c].values()), count[c], average(c).quantize(Decimal("0.01"))] for c in order),
                         ["total", *(sum(table[c][m] for c in order) for m in months), total, len(kept), sum(map(average, order)).quantize(Decimal("0.01"))]], "Spending")
            print(f"\nsaved in {a.out}")
    by = defaultdict(lambda: [0, Decimal(0), ""])
    for _, t, v, name in kept:
        if name == OPEN or not rules:
            by[shop(t)][0] += 1
            by[shop(t)][1] += v
            by[shop(t)][2] = t
    if by:
        print(f"\n{'not sorted yet' if rules else 'to sort'}, {len(by)} shops and people ({money(sum(x[1] for x in by.values()))}):\nshop | times | all | example")
        for name, (n, v, t) in sorted(by.items(), key=lambda x: -x[1][1])[:a.top]:
            print(f"{name} | {n} | {money(v)} | {t[:60]}")
        if len(by) > a.top:
            print(f"... and {len(by) - a.top} more ({money(sum(x[1] for x in sorted(by.values(), key=lambda x: -x[1])[a.top:]))}); --top {len(by)} shows all")
    if a.items:
        save(a.items, [["date", "text", "amount", "category"], *map(list, items)], "Charges")
        print(f"\nevery charge is in {a.items}")
    if s.unsure:
        print("\nnote: the dates could be day/month or month/day; read as day/month. Check one with the user, and use --month-first if needed.")
    if s.skipped:
        print(f"\nnote: {s.skipped} rows had no readable date or amount and were left out")


if __name__ == "__main__":
    main()
