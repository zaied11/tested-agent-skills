#!/usr/bin/env python3
"""Count working days, or find the date some days, weeks or months away.

  python workdays.py between 2027-01-04 2027-02-01 --holidays 2027-01-06
  python workdays.py add 2027-01-04 10 --weekend fri,sat --holidays holidays.txt
  python workdays.py add 2027-01-31 3 --unit months                                  also days, weeks and years, for notice periods and deadlines
  python workdays.py table leave.xlsx --holidays holidays.ics --out leave-days.xlsx        many periods, from the columns start and end

--holidays takes dates separated by commas, or a file: a list, a table or a calendar (.ics); text beside the dates is ignored
--worked takes the same: days of a weekend that are worked to make up for a holiday, as in China or Hungary
--half takes the same: days that count half, such as 24 December in some offices
"""
import argparse
import calendar
import os
import re
import sys
from datetime import date, timedelta
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from figures import apart, dates
from files import fields, read, save

WEEK = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def days(given, what):
    """The dates in a text or in a file."""
    text = read(given) if os.path.isfile(given.partition("#")[0]) else given
    if "BEGIN:VCALENDAR" in text:
        out = set()
        for event in text.split("BEGIN:VEVENT")[1:]:
            first, last = (re.search(rf"^{k}[^:\n]*:(\d{{4}})(\d\d)(\d\d)(T?)", event, re.M) for k in ("DTSTART", "DTEND"))
            start = date(*map(int, first.groups()[:3]))
            end = date(*map(int, last.groups()[:3])) if last else start
            out |= {start + timedelta(i) for i in range(max(1, (end - start).days + bool(last and last[4])))}
        return out
    parts = [x for line in text.splitlines() for x in (re.split(r"[,;]\s*(?=\d)", line) if len(re.findall(r"\d{4}", line)) > 1 else [line]) if re.search(r"\d", x)]
    exact = [re.search(r"\d{4}-\d{1,2}-\d{1,2}", x) for x in parts]
    found, unclear = dates([m[0] if m else re.sub(r"\s[-–:]\s.*", "", x) for m, x in zip(exact, parts)])
    lost = [x.strip() for x, d in zip(parts, found) if not d]
    if text.strip() and (not parts or lost or unclear):
        sys.exit(f"error: in the {what}: " + (f"cannot read {lost[0]!r} as a date" if lost else "the dates can be read in two ways" if unclear else "no dates found") + ". Write them as 2027-01-06")
    return {d for d in found if d}


def shift(day, n, unit):
    """n days, weeks, months or years later. 31 January and one month is the last day of February."""
    if unit in ("days", "weeks"):
        return day + timedelta(n * (7 if unit == "weeks" else 1))
    months = 12 * day.year + day.month - 1 + n * (12 if unit == "years" else 1)
    year, month = months // 12, months % 12 + 1
    return date(year, month, min(day.day, calendar.monthrange(year, month)[1]))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="job", required=True)
    b = sub.add_parser("between")
    b.add_argument("start", type=date.fromisoformat)
    b.add_argument("end", type=date.fromisoformat)
    d = sub.add_parser("add")
    d.add_argument("start", type=date.fromisoformat)
    d.add_argument("days", type=int)
    d.add_argument("--unit", choices=["workdays", "days", "weeks", "months", "years"], default="workdays")
    t = sub.add_parser("table")
    t.add_argument("file")
    t.add_argument("--columns", help='other column names, such as "start=Von, end=Bis"')
    t.add_argument("--out", help="save the table with the working days of every row, as .xlsx or .csv")
    for x in (b, d, t):
        x.add_argument("--weekend", default="sat,sun")
        x.add_argument("--holidays", default="")
        x.add_argument("--worked", default="", help="days that are worked although they fall on the weekend")
        x.add_argument("--half", default="", help="days that count half")
    a = p.parse_args()
    weekend = {x.strip().lower()[:3] for x in a.weekend.split(",") if x.strip()}
    if not weekend <= set(WEEK) or len(weekend) == 7:
        sys.exit("error: write the weekend like sat,sun or fri,sat")
    holidays, worked, half = days(a.holidays, "holidays"), days(a.worked, "worked days"), days(a.half, "half days")
    works = lambda x: x in worked or WEEK[x.weekday()] not in weekend and x not in holidays
    count = lambda span: sum(0.5 if x in half else 1 for x in span if works(x))
    say = lambda x: f"{NAMES[x.weekday()]} {x}"
    if a.job == "table":
        rows = fields(a.file, ("start", "end"), a.columns)
        read_, unclear = dates([apart(r[k])[0] for k in ("start", "end") for _, r in rows])
        if unclear:
            sys.exit("error: the dates can be read in two ways. Write them as 2027-01-06")
        out, span, total = [], [], 0
        for (n, r), first, last in zip(rows, read_, read_[len(rows):]):
            if not first or not last or last < first:
                sys.exit(f"error: line {n}: " + (f"cannot read {r['start' if not first else 'end']!r} as a date" if not first or not last else "the end lies before the start"))
            those = [first + timedelta(i) for i in range((last - first).days + 1)]
            span += those
            out.append([*({"start": first, "end": last}.get(k, v) for k, v in r.items()), count(those)])
            total += out[-1][-1]
            print(f"line {n}: {'  '.join(v for k, v in r.items() if k not in ('start', 'end') and v)[:60]}  {first} to {last}: {out[-1][-1]:g}")
        print(f"\n{total:g} working days in {len(out)} rows, counting the first and the last day of each")
        if a.out:
            save(a.out, [[*rows.heads, "working days"], *out], "Days")
            print(f"saved in {a.out}")
    elif a.job == "between":
        first, last = sorted((a.start, a.end))
        span = [first + timedelta(i) for i in range((last - first).days + 1)]
        n = count(span)
        print(f"{n:g} working days from {say(first)} to {say(last)}, counting both of these days")
        print(f"{n - count([first]):g} if the first day is not counted")
        print(f"{(last - first).days} calendar days lie between the two dates")
    elif a.unit != "workdays":
        try:
            day = shift(a.start, a.days, a.unit)
        except (ValueError, OverflowError):
            sys.exit("error: that date lies outside the calendar")
        span = [day]
        print(f"{say(day)}\nThat is {abs(a.days)} {a.unit} {'after' if a.days >= 0 else 'before'} {say(a.start)}")
        if a.unit in ("months", "years"):
            print(f"To the end of a month: {say(day.replace(day=calendar.monthrange(day.year, day.month)[1]))}")
        if not works(day):
            for word, step in (("next", 1), ("previous", -1)):
                x = day
                while not works(x):
                    x += timedelta(step)
                print(f"This is not a working day. The {word} one is {say(x)}" if step > 0 else f"The {word} one is {say(x)}")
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
    hit = sorted({x for x in span if x in holidays and WEEK[x.weekday()] not in weekend})
    if hit:
        print("holidays left out: " + ", ".join(map(say, hit)))
    elif not holidays:
        print("note: no public holidays were given")


if __name__ == "__main__":
    main()
