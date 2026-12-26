#!/usr/bin/env python3
"""Judge an A/B test, or plan its size.

  python ab_test.py judge 120/2400 156/2380      buyers/visitors for A, then for B
  python ab_test.py plan 5 6                     visitors needed to notice a rise from 5% to 6%
"""
import argparse
import math
import sys
from statistics import NormalDist

sys.stdout.reconfigure(encoding="utf-8")
Z = NormalDist()


def wilson(k, n, z):
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return mid - half, mid + half


def difference(k1, n1, k2, n2, level):
    """Range for (rate B - rate A), by Newcombe's method, which also holds for small groups."""
    z = Z.inv_cdf(0.5 + level / 200)
    p1, p2, (l1, u1), (l2, u2) = k1 / n1, k2 / n2, wilson(k1, n1, z), wilson(k2, n2, z)
    d = p2 - p1
    return d - math.sqrt((p2 - l2) ** 2 + (u1 - p1) ** 2), d + math.sqrt((u2 - p2) ** 2 + (p1 - l1) ** 2)


def sample(p1, p2, power, level):
    za, zb, m = Z.inv_cdf(0.5 + level / 200), Z.inv_cdf(power / 100), (p1 + p2) / 2
    return math.ceil((za * math.sqrt(2 * m * (1 - m)) + zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / (p1 - p2) ** 2)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="job", required=True)
    j = sub.add_parser("judge")
    j.add_argument("a")
    j.add_argument("b")
    q = sub.add_parser("plan")
    q.add_argument("now", type=float, help="today's rate in percent")
    q.add_argument("wanted", type=float, help="the smallest rate worth finding, in percent")
    q.add_argument("--power", type=float, default=80)
    for x in (j, q):
        x.add_argument("--confidence", type=float, default=95)
    a = p.parse_args()
    if not 50 < a.confidence < 100:
        sys.exit("error: the confidence must be between 50 and 100")
    if a.job == "plan":
        if not 0 < a.now < 100 or not 0 < a.wanted < 100 or a.now == a.wanted or not 50 <= a.power < 100:
            sys.exit("error: give two different rates between 0 and 100 percent")
        n = sample(a.now / 100, a.wanted / 100, a.power, a.confidence)
        print(f"{n:,} visitors for each version, {2 * n:,} together")
        print(f"With that, a real change from {a.now:g}% to {a.wanted:g}% is noticed {a.power:g} times out of 100.")
        return
    try:
        (k1, n1), (k2, n2) = ([int(x.replace(",", "")) for x in v.split("/")] for v in (a.a, a.b))
        assert 0 <= k1 <= n1 and 0 <= k2 <= n2 and n1 and n2
    except (ValueError, AssertionError):
        sys.exit("error: write each result as buyers/visitors, such as 120/2400")
    low, high = difference(k1, n1, k2, n2, a.confidence)
    r1, r2 = k1 / n1, k2 / n2
    print(f"A {r1 * 100:.2f}% ({k1:,} of {n1:,})    B {r2 * 100:.2f}% ({k2:,} of {n2:,})")
    print(f"B minus A: {(r2 - r1) * 100:+.2f} points, and with {a.confidence:g}% confidence between {low * 100:+.2f} and {high * 100:+.2f}")
    if low > 0 or high < 0:
        print(f"VERDICT: {'B' if low > 0 else 'A'} is better")
    else:
        print("VERDICT: no winner yet")
        if r1 != r2 and 0 < r1 < 1 and 0 < r2 < 1:
            print(f"If the difference seen so far is real, about {sample(r1, r2, 80, a.confidence):,} visitors for each version would show it.")
    if min(k1, k2, n1 - k1, n2 - k2) < 5:
        print("note: fewer than five in one group, so a handful of people decide this result")
    off = abs(n1 - n2) / math.sqrt(n1 + n2)
    if off > 3.29:
        print(f"WARNING: {n1:,} against {n2:,} visitors is too uneven for a fair 50/50 split. Find the cause before using the result.")


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
