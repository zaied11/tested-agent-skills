#!/usr/bin/env python3
"""Rank options by weighted criteria and test how solid the ranking is.

  python decide.py matrix.csv

Columns (Excel, OpenDocument or CSV): criterion, weight, better (high or low, optional), then one column per option.
With "better", real numbers such as prices are turned into points from 0 (worst) to 10 (best).
"""
import argparse
import sys
from decimal import InvalidOperation
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from figures import decimal_comma, number
from files import table


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    a = p.parse_args()
    found = table(a.file, need=("criterion", "weight"))
    names_of = {c: c.casefold() if c.casefold() in ("criterion", "weight", "better") else c for c in found.columns}
    rows = [(n, {names_of[c]: v for c, v in r.items()}) for n, r in found]
    rows = [(n, r) for n, r in rows if r.get("criterion")]
    if not rows or "weight" not in rows[0][1]:
        sys.exit("error: the file needs the columns criterion and weight, then one column per option")
    options = [k for k in names_of.values() if k not in ("criterion", "weight", "better") and any(r[k] for _, r in rows)]
    if len(options) < 2:
        sys.exit("error: at least two options are needed")
    names, weights, points, notes = [], [], [], []
    for n, r in rows:
        try:
            comma = decimal_comma([r[o] for o in options], found.mark)
            w, raw = float(number(r["weight"])), [float(number(r[o], comma)) for o in options]
            if w < 0:
                raise ValueError
        except (ValueError, InvalidOperation):
            sys.exit(f"error: line {n} ({r['criterion']}): every option needs a number, and the weight must not be negative")
        better = (r.get("better") or "").strip().lower()
        if better not in ("", "high", "low"):
            sys.exit(f"error: line {n}: better must be high, low or empty")
        if better:
            low, high = min(raw), max(raw)
            if 0 < (high - low) < 0.15 * max(abs(high), abs(low)):
                notes.append(f"{r['criterion']}: {low:g} and {high:g} differ by only {100 * (high - low) / max(abs(high), abs(low)):.0f}%, but the worst gets 0 points and the best 10. If that difference hardly matters, lower the weight or give points from 0 to 10")
            raw = [5.0 if high == low else 10 * (v - low) / (high - low) if better == "high" else 10 * (high - v) / (high - low) for v in raw]
        elif not all(0 <= v <= 10 for v in raw):
            sys.exit(f"error: line {n} ({r['criterion']}): scores go from 0 to 10; for real numbers write high or low in a column 'better'")
        names.append(r["criterion"].strip())
        weights.append(w)
        points.append(raw)
    if not sum(weights):
        sys.exit("error: all weights are zero")
    score = [sum(w * v[i] for w, v in zip(weights, points)) / sum(weights) for i in range(len(options))]
    order = sorted(range(len(options)), key=lambda i: -score[i])
    top = order[0]
    for place, i in enumerate(order, 1):
        strong = max(range(len(names)), key=lambda k: weights[k] * (points[k][i] - sum(points[k]) / len(options)))
        weak = min(range(len(names)), key=lambda k: weights[k] * (points[k][i] - sum(points[k]) / len(options)))
        print(f"{place}. {options[i]}: {score[i]:.2f} of 10   helped most by {names[strong]}, hurt most by {names[weak]}")
    gap = score[top] - score[order[1]]
    if gap < 1e-9:
        print(f"\nExact tie: {options[top]} and {options[order[1]]}. The smallest change of a weight decides between them.")
    else:
        print(f"\n{'Nearly a tie' if gap < 0.3 else 'Clear lead' if gap >= 1.5 else 'Small lead'}: {options[top]} is {gap:.2f} points ahead of {options[order[1]]}")

    def leads(i, k, w):
        """Is option i first when criterion k has weight w?"""
        total = lambda j: sum((w if c == k else weights[c]) * v[j] for c, v in enumerate(points))
        return all(total(i) >= total(j) for j in range(len(options)))
    flips = []
    for k in range(len(names)):
        rest = lambda i: sum(w * v[i] for j, (w, v) in enumerate(zip(weights, points)) if j != k)
        for i in order[1:]:
            slope = points[k][top] - points[k][i]
            if abs(slope) > 1e-12:
                w = -(rest(top) - rest(i)) / slope
                if w >= 0 and abs(w - weights[k]) > 1e-9 and (w > weights[k]) == (slope < 0) and leads(i, k, max(w + (1e-6 if slope < 0 else -1e-6), 0)):
                    flips.append((abs(w - weights[k]) / max(weights[k], 1), k, w, i))
    best = {}
    for change, k, w, i in sorted(flips):
        best.setdefault((k, w > weights[k]), (change, k, w, i))
    near = [x for x in sorted(best.values()) if x[2] <= 3 * max(max(weights), 1)]
    print("\nWhat would change the winner:")
    for _, k, w, i in near[:6]:
        print(f"  {options[i]} wins if the weight of {names[k]} {'rises above' if w > weights[k] else 'falls below'} {w:.1f} (now {weights[k]:g})")
    if not near:
        print("  no single weight, within reason")
    for i in range(len(options)):
        for j in range(len(options)):
            if i != j and all(v[i] <= v[j] for v in points) and any(v[i] < v[j] for v in points):
                print(f"note: {options[i]} is never better than {options[j]}, so it can be dropped")
                break
    for text in notes:
        print(f"note: {text}")


if __name__ == "__main__":
    main()
