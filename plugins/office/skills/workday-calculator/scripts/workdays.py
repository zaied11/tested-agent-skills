#!/usr/bin/env python3
"""Count working days, or find the date some working days away.

  python workdays.py between 2027-01-04 2027-02-01 --holidays 2027-01-06
  python workdays.py add 2027-01-04 10 --weekend fri,sat --holidays holidays.txt

--holidays takes dates separated by commas, or a file with one date per line (text after the date is ignored)
--worked takes the same: days of a weekend that are worked to make up for a holiday, as in China or Hungary
"""
import argparse
import os
import re
import sys
from datetime import date, timedelta

sys.stdout.reconfigure(encoding="utf-8")
WEEK = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def days(given, what):
    """The dates in a text or in a file."""
    text = open(given, encoding="utf-8-sig").read() if os.path.isfile(given) else given
    try:
        found = {date.fromisoformat(x) for x in re.findall(r"\d{4}-\d\d-\d\d", text, re.A)}
    except ValueError as e:
        sys.exit(f"error: in the {what}: {e}")
    if text.strip() and not found:
        sys.exit(f"error: no dates like 2027-01-06 in the {what}")
    return found


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="job", required=True)
    b = sub.add_parser("between")
    b.add_argument("start", type=date.fromisoformat)
    b.add_argument("end", type=date.fromisoformat)
    d = sub.add_parser("add")
    d.add_argument("start", type=date.fromisoformat)
    d.add_argument("days", type=int)
    for x in (b, d):
        x.add_argument("--weekend", default="sat,sun")
        x.add_argument("--holidays", default="")
        x.add_argument("--worked", default="", help="days that are worked although they fall on the weekend")
    a = p.parse_args()
    weekend = {x.strip().lower()[:3] for x in a.weekend.split(",") if x.strip()}
    if not weekend <= set(WEEK) or len(weekend) == 7:
        sys.exit("error: write the weekend like sat,sun or fri,sat")
    holidays, worked = days(a.holidays, "holidays"), days(a.worked, "worked days")
    works = lambda x: x in worked or WEEK[x.weekday()] not in weekend and x not in holidays
    say = lambda x: f"{NAMES[x.weekday()]} {x}"
    if a.job == "between":
        first, last = sorted((a.start, a.end))
        span = [first + timedelta(i) for i in range((last - first).days + 1)]
        n = sum(map(works, span))
        print(f"{n} working days from {say(first)} to {say(last)}, counting both of these days")
        print(f"{n - works(first)} if the first day is not counted")
        print(f"{(last - first).days} calendar days lie between the two dates")
    else:
        step, day, left, span = 1 if a.days >= 0 else -1, a.start, abs(a.days), []
        while left:
            day += timedelta(step)
            span.append(day)
            left -= works(day)
        print(f"{say(day)}\nThat is {abs(a.days)} working days {'after' if step > 0 else 'before'} {say(a.start)}, counting from the {'next' if step > 0 else 'previous'} day")
        if not a.days and not works(day):
            print("note: this is not a working day")
    if made_up := sorted(worked & set(span)):
        print("counted although on a weekend: " + ", ".join(map(say, made_up)))
    hit = sorted(x for x in span if x in holidays and WEEK[x.weekday()] not in weekend)
    if hit:
        print("holidays left out: " + ", ".join(map(say, hit)))
    elif not holidays:
        print("note: no public holidays were given")


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
