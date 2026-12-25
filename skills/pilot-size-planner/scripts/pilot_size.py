#!/usr/bin/env python3
"""How many people must test an app before a success rate can be claimed?

  python pilot_size.py need 90            people needed to prove that 90% get a good result
  python pilot_size.py proves 10 10       what 10 good results out of 10 really prove

Exact binomial arithmetic at 95% confidence; change it with --confidence. Python 3.9+, no packages.
"""
import argparse
import math
import sys


def at_least(good, people, rate):
    """Chance of this many good results or more when the true rate is `rate`."""
    if good <= 0:
        return 1.0
    log = lambda i: (math.lgamma(people + 1) - math.lgamma(i + 1) - math.lgamma(people - i + 1)
                     + i * math.log(rate) + (people - i) * math.log1p(-rate))
    return math.fsum(math.exp(log(i)) for i in range(good, people + 1))


def proven_rate(good, people, confidence=0.95):
    """The highest rate this result proves."""
    low, high = 0.0, 1.0
    for _ in range(60):
        mid = (low + high) / 2
        low, high = (mid, high) if at_least(good, people, mid) <= 1 - confidence else (low, mid)
    return low


def people_needed(rate, misses, confidence=0.95):
    people = misses + 1
    while at_least(people - misses, people, rate) > 1 - confidence:
        people += 1
    return people


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    need, proves = sub.add_parser("need"), sub.add_parser("proves")
    need.add_argument("percent", type=float)
    proves.add_argument("good", type=int)
    proves.add_argument("people", type=int)
    for s in (need, proves):
        s.add_argument("--confidence", type=float, default=95)
    a = p.parse_args()
    if not 50 <= a.confidence < 100:
        p.error("--confidence must be from 50 to below 100")
    if a.command == "need":
        if not 1 <= a.percent <= 99.5:
            p.error("percent must be from 1 to 99.5")
        print(f"To prove {a.percent:g}% at {a.confidence:g}% confidence:\n\nbad results   people needed")
        for misses in range(4):
            print(f"{misses:>11}   {people_needed(a.percent / 100, misses, a.confidence / 100):>13}")
        print("\nChoose the number before you start, and judge once at the end.")
        return 0
    if not 0 <= a.good <= a.people or a.people < 1:
        p.error("give the good results first, then the total")
    rate = proven_rate(a.good, a.people, a.confidence / 100) if a.good else 0.0
    print(f"{a.good} good results out of {a.people} prove that at least {math.floor(rate * 100)}% of people get a good "
          f"result ({a.confidence:g}% confidence).")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
