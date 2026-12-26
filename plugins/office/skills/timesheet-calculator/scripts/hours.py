#!/usr/bin/env python3
"""Add up working times exactly: breaks, shifts past midnight, overtime, night and weekend hours, and the pay.

  python hours.py times.csv
  python hours.py times.xlsx --pay 15.50 --overtime-week 40 --overtime-rate 1.5 --night 22-6 --night-extra 25 --out hours.xlsx
  python hours.py times.csv --target-week 38.5 --auto-break 6=30,9=45 --by project

Columns of the Excel, OpenDocument or CSV file: start and end (2027-01-05 08:30, or only 08:30 with a column date), and optionally date, break (30 or 0:30),
name (for several people) and any others, such as project. Times can be written as 18:30, 18.30, 6:30 PM or 1830.
"""
import argparse
import re
import sys
from collections import defaultdict
from datetime import datetime, time, timedelta, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from figures import apart, clock, dates, number
from files import fields, save

WEEK = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
hm = lambda m: f"{'-' if m < 0 else ''}{abs(m) // 60}:{abs(m) % 60:02}"
both = lambda m: f"{hm(m)} ({m / 60:.2f})"


def span(text):
    """Minutes of a break: 30, 0:30, 1:15, 1h, 45 min."""
    t = text.casefold().strip()
    if not t:
        return 0
    if m := re.fullmatch(r"(\d+)\s*[:h.]\s*(\d\d)(?::00)?(?:\s*(?:m|min|h))?", t):
        return 60 * int(m[1]) + int(m[2])
    if m := re.fullmatch(r"(\d+)\s*(?:m|min|mins|minutes?)?", t):
        return int(m[1])
    if m := re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*(?:h|hrs?|hours?|std)", t):
        return round(float(m[1].replace(",", ".")) * 60)
    raise ValueError(f"cannot read the break {text!r}. Write 30 or 0:30")


def amount(text):
    try:
        return number(text)
    except InvalidOperation:
        raise argparse.ArgumentTypeError(f"{text!r} is not a number such as 15.50")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("--pay", type=amount, help="pay for one hour")
    p.add_argument("--overtime-day", type=amount, help="hours in a day after which overtime begins, such as 8")
    p.add_argument("--overtime-week", type=amount, help="hours in a week after which overtime begins, such as 40")
    p.add_argument("--overtime-rate", type=amount, default=Decimal("1.5"), help="1.5 pays an hour of overtime one and a half times")
    p.add_argument("--night", default="22-6", help="the night hours, such as 22-6 or 23:30-5")
    p.add_argument("--night-extra", type=amount, default=Decimal(0), help="percent on top for night hours")
    p.add_argument("--weekend", default="sat,sun", help="days with weekend pay")
    p.add_argument("--weekend-extra", type=amount, default=Decimal(0), help="percent on top for hours on these days")
    p.add_argument("--holidays", default="", help="dates such as 2027-01-06; they count like the weekend")
    p.add_argument("--target-week", type=amount, help="agreed hours in a week; shows the balance")
    p.add_argument("--auto-break", default="", help="break that is taken off when none is written: 6=30,9=45 means 30 minutes above 6 hours, 45 above 9")
    p.add_argument("--round", type=int, default=1, metavar="MINUTES", help="round starts and ends to the nearest 5, 6, 10 or 15 minutes")
    p.add_argument("--week-start", choices=WEEK, default="mon")
    p.add_argument("--rest", type=amount, help="name pauses between two shifts that are shorter than so many hours, such as 11")
    p.add_argument("--tz", help="time zone, such as Europe/Berlin: counts the real hours in the nights when the clocks change")
    p.add_argument("--by", help="also add up by this column, such as project")
    p.add_argument("--month-first", action="store_true", default=None)
    p.add_argument("--columns", help='other column names in the file, such as "start=Beginn, end=Ende, break=Pause, date=Datum"')
    p.add_argument("--out", help="save every shift with its hours as .xlsx or .csv")
    a = p.parse_args()
    try:
        zone = ZoneInfo(a.tz) if a.tz else None
        night_from, night_to = (clock(x) + 0 for x in a.night.split("-"))
        auto = sorted(((float(k) * 60, int(v)) for k, v in (x.split("=") for x in a.auto_break.split(",") if x)), reverse=True)
        free = {WEEK.index(x.strip()[:3].lower()) for x in a.weekend.split(",") if x.strip()}
        holidays = {datetime.strptime(x, "%Y-%m-%d").date() for x in re.findall(r"\d{4}-\d\d-\d\d", a.holidays)}
    except (ZoneInfoNotFoundError, ValueError, TypeError, IndexError):
        sys.exit("error: check --tz (Europe/Berlin), --night (22-6), --auto-break (6=30,9=45), --weekend (sat,sun) and --holidays (2027-01-06)")
    rows = fields(a.file, ("start", "end"), a.columns)
    by = re.sub(r"[\s_-]+", "_", a.by.strip().casefold()) if a.by else None
    if by and by not in rows.columns:
        sys.exit(f"error: the file has no column {a.by}. It has: {', '.join(rows.heads)}")
    # Each cell as (date, time). A cell with only a time belongs to the column date.
    split = lambda cell, day: (day, cell) if clock(cell) is not None or not cell else apart(cell)
    parts = [[split(r["start"], r.get("date", "")), split(r["end"], "")] for _, r in rows]
    read, unclear = dates([d for two in parts for d, _ in two], a.month_first)
    if unclear:
        sys.exit("error: the dates can be read in two ways. Write them as 2027-01-05, or add --month-first if 05/01 is 1 May")
    shifts, notes, day_before = [], [], {}
    to_step = lambda m: round(m / a.round) * a.round
    for i, ((n, r), ((first_text, start_text), (_, end_text))) in enumerate(zip(rows, parts)):
        who, first, last = r.get("name", ""), read[2 * i], read[2 * i + 1]
        first = first or (day_before.get(who) if not first_text else None)  # a date that stands only in the first row of the day
        day_before[who] = first
        if not r["start"] and not r["end"]:
            continue
        began, ended = clock(start_text), clock(end_text)
        if first is None or began is None or ended is None:
            why = "the start is missing" if not r["start"] else "the end is missing" if not r["end"] else f"cannot read the date {first_text!r}" if first is None else f"cannot read the time {(r['start'] if began is None else r['end'])!r}"
            notes.append(f"line {n}: left out, {why}")
            continue
        start = datetime.combine(first, time()) + timedelta(minutes=to_step(began))
        end = datetime.combine(last or first, time()) + timedelta(minutes=to_step(ended))
        if not last and end <= start:
            end += timedelta(days=1)
        real = lambda t: t.replace(tzinfo=zone).astimezone(timezone.utc) if zone else t
        whole = round((real(end) - real(start)).total_seconds() / 60)
        try:
            off = span(r.get("break", ""))
        except ValueError as e:
            sys.exit(f"error: line {n}: {e}")
        if not r.get("break"):
            off = next((v for k, v in auto if whole > k), 0)
        if whole <= 0 or off >= whole:
            sys.exit(f"error: line {n}: the end is not after the start, or the break is longer than the shift")
        if whole > 16 * 60:
            notes.append(f"line {n}: a shift of {hm(whole)} hours; check the times")
        if zone and whole != (end - start).total_seconds() // 60:
            notes.append(f"line {n}: the clocks change during this shift; the real {hm(whole)} hours were counted")
        # Minute by minute within the shift: night, and weekend or holiday, also when it begins on another day.
        dark = bright_free = 0
        for k in range(int((end - start).total_seconds() // 60)):
            t = start + timedelta(minutes=k)
            m = 60 * t.hour + t.minute
            dark += night_from <= m or m < night_to if night_from > night_to else night_from <= m < night_to
            bright_free += t.weekday() in free or t.date() in holidays
        work = whole - off
        shifts.append({"line": n, "who": who, "start": start, "end": end, "off": off, "work": work, "night": min(dark, work), "free": min(bright_free, work), "row": r})
    if not shifts:
        sys.exit("error: no shift with a start and an end" + "".join(f"\n  {x}" for x in notes))
    shifts.sort(key=lambda s: (s["who"], s["start"]))
    for s, t in zip(shifts, shifts[1:]):
        if s["who"] == t["who"]:
            gap = (t["start"] - s["end"]).total_seconds() / 3600
            if gap < 0:
                notes.append(f"lines {s['line']} and {t['line']}: these shifts overlap; the shared time counts twice")
            elif a.rest and t["start"].date() != s["start"].date() and gap < a.rest:
                notes.append(f"line {t['line']}: only {gap:.1f} hours of rest before this shift")
    monday = lambda d: d - timedelta((d.weekday() - WEEK.index(a.week_start)) % 7)
    people = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))  # {name: {week: {day: minutes}}}
    for s in shifts:
        people[s["who"]][monday(s["start"].date())][s["start"].date()] += s["work"]
    print("date | start | end | break | hours")
    for s in shifts:
        print(f"{s['who'] + ' ' if s['who'] else ''}{s['start']:%a %Y-%m-%d} | {s['start']:%H:%M} | {s['end']:%H:%M}{' (+1)' if s['end'].date() > s['start'].date() else ''} | {hm(s['off']) if s['off'] else '-'} | {both(s['work'])}")
    limit_day, limit_week = (int(x * 60) if x else None for x in (a.overtime_day, a.overtime_week))
    for who, weeks in people.items():
        mine, over, balance = [s for s in shifts if s["who"] == who], 0, 0
        print(f"\n{who + ': ' if who else ''}week from | hours" + (" | overtime" if limit_day or limit_week else "") + (" | balance" if a.target_week else ""))
        for first, days in sorted(weeks.items()):
            total = sum(days.values())
            daily = sum(max(0, m - limit_day) for m in days.values()) if limit_day else 0
            extra = daily + (max(0, total - daily - limit_week) if limit_week else 0)  # an hour is overtime once, not for the day and for the week
            over += extra
            balance += total - int((a.target_week or 0) * 60)
            print(f"{first} | {both(total)}" + (f" | {hm(extra)}" if limit_day or limit_week else "") + (f" | {hm(total - int(a.target_week * 60))}" if a.target_week else ""))
        work, dark, bright = (sum(s[k] for s in mine) for k in ("work", "night", "free"))
        print(f"all: {both(work)} hours in {len(mine)} shifts" + (f", overtime {both(over)}" if limit_day or limit_week else "") + (f", balance {hm(balance)}" if a.target_week else "")
              + (f", at night ({a.night}) {both(dark)}" if dark else "") + (f", on weekends and holidays {both(bright)}" if bright else ""))
        if a.pay:
            hour = lambda m: Decimal(m) / 60 * a.pay
            pays = [("hours", hour(work)), ("overtime", hour(over) * (a.overtime_rate - 1)), ("night", hour(dark) * a.night_extra / 100), ("weekend and holidays", hour(bright) * a.weekend_extra / 100)]
            cent = lambda v: v.quantize(Decimal("0.01"), ROUND_HALF_UP)
            print("pay: " + " + ".join(f"{name} {cent(v):,}" for name, v in pays if v) + f" = {cent(sum(v for _, v in pays)):,}")
    if by:
        sums = defaultdict(int)
        for s in shifts:
            sums[s["row"][by] or "(empty)"] += s["work"]
        print(f"\n{a.by}: " + "; ".join(f"{k} {both(v)}" for k, v in sorted(sums.items(), key=lambda x: -x[1])))
    if notes:
        print("\ncheck:", *(f"  {x}" for x in notes), sep="\n")
    if a.out:
        more = [c for c in rows.columns if c not in ("name", "date", "start", "end", "break")]
        save(a.out, [["name", "start", "end", "break", "hours", "hours (h:mm)", "night", "weekend", *more], *([s["who"], s["start"], s["end"], s["off"], (Decimal(s["work"]) / 60).quantize(Decimal("0.01"), ROUND_HALF_UP), hm(s["work"]),
             hm(s["night"]) if s["night"] else "", hm(s["free"]) if s["free"] else "", *(s["row"][c] for c in more)] for s in shifts)], "Hours")
        print(f"\nsaved in {a.out}")


if __name__ == "__main__":
    main()
