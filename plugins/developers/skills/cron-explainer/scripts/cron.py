#!/usr/bin/env python3
"""Explain a cron expression and list its next runs.

  python cron.py "*/15 9-17 * * 1-5" --tz Europe/Berlin
  python cron.py "0 3 * * *" --tz America/New_York --from 2027-03-13 --count 3
"""
import argparse
import re
import sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

sys.stdout.reconfigure(encoding="utf-8")
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
DAYS = "sun mon tue wed thu fri sat".split()
LONG_DAYS = "Sunday Monday Tuesday Wednesday Thursday Friday Saturday".split()
LONG_MONTHS = "January February March April May June July August September October November December".split()
SHORT = {"@hourly": "0 * * * *", "@daily": "0 0 * * *", "@midnight": "0 0 * * *", "@weekly": "0 0 * * 0", "@monthly": "0 0 1 * *", "@yearly": "0 0 1 1 *", "@annually": "0 0 1 1 *"}
FIELDS = [("minute", 0, 59, []), ("hour", 0, 23, []), ("day of the month", 1, 31, []), ("month", 1, 12, MONTHS), ("weekday", 0, 7, DAYS)]


def field(text, name, low, high, names):
    def one(x):
        x = x.lower()
        if x in names:
            return names.index(x) + (1 if name == "month" else 0)
        if not x.isdigit() or not low <= int(x) <= high:
            raise ValueError(f"{x!r} does not fit in the field for the {name} ({low} to {high})")
        return int(x)
    out = set()
    for part in text.split(","):
        body, _, step = part.partition("/")
        if step and (not step.isdigit() or not int(step)):
            raise ValueError(f"cannot read the step in {part!r}")
        if body == "*":
            a, b = low, 6 if name == "weekday" else high
        elif "-" in body:
            a, b = map(one, body.split("-", 1))
            if a > b:
                raise ValueError(f"the range {body!r} runs backwards")
        else:
            a = one(body)
            b = high if step else a
        out |= set(range(a, b + 1, int(step or 1)))
    return {x % 7 for x in out} if name == "weekday" else out


def words(values, names=None):
    v = sorted(values)
    show = lambda x: names[x] if names else str(x)
    if len(v) > 2 and v == list(range(v[0], v[-1] + 1)):
        return f"{show(v[0])} to {show(v[-1])}"
    return show(v[0]) if len(v) == 1 else ", ".join(map(show, v[:-1])) + f" and {show(v[-1])}"


def explain(raw, sets):
    minute, hour, day, month, week = sets
    step = re.fullmatch(r"\*/(\d+)", raw[0])
    if raw[0] == "*":
        when = "every minute"
    elif step and 60 % int(step[1]) == 0:
        when = f"every {step[1]} minutes"
    elif len(minute) * len(hour) <= 6:
        when = "at " + words_time([f"{h:02}:{m:02}" for h in sorted(hour) for m in sorted(minute)])
    else:
        when = "at minute " + words(minute)
    if not when.startswith("at ") or when.startswith("at minute"):
        hs = re.fullmatch(r"\*/(\d+)", raw[1])
        if raw[1] == "*":
            when += " of every hour" if when.startswith("at minute") else ""
        elif hs:
            when += f", in the hours {words(hour)}"
        else:
            when += f", from {min(hour):02}:00 to {max(hour):02}:59" if len(hour) > 1 and len(hour) == max(hour) - min(hour) + 1 else f", in the hours {words(hour)}"
    d, w = not raw[2].startswith("*"), not raw[4].startswith("*")
    on_day, on_week = f"on day {words(day)} of the month", f"on {words(week, LONG_DAYS)}"
    when += {(0, 0): ", every day", (1, 0): f", {on_day}", (0, 1): f", {on_week}", (1, 1): f", {on_day} OR {on_week}"}[(d, w)] if raw[2] == "*" or d else f", {on_day}"
    return when + ("" if raw[3] == "*" else f", only in {words({m - 1 for m in month}, LONG_MONTHS)}")


def words_time(items):
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + f" and {items[-1]}"


def runs(raw, sets, start, zone, count):
    """The next run times. Times that the clocks skip are left out; repeated ones run once."""
    minute, hour, day, month, week = sets
    either = not raw[2].startswith("*") and not raw[4].startswith("*")
    out, d, skipped = [], start.date(), []
    for _ in range(366 * 9):
        if d.month in month:
            a, b = d.day in day, (d.weekday() + 1) % 7 in week
            if (a or b) if either else (a and b):
                for h in sorted(hour):
                    for m in sorted(minute):
                        t = datetime(d.year, d.month, d.day, h, m, tzinfo=zone)
                        if t.astimezone(timezone.utc).astimezone(zone).replace(tzinfo=None) != t.replace(tzinfo=None):
                            skipped.append(t)
                        elif t > start:
                            out.append(t)
                            if len(out) == count:
                                return out, skipped
        d += timedelta(1)
    return out, skipped


NEW = {"Africa/Casablanca": 0, "Africa/El_Aaiun": 0, "America/Havana": -4, "Cuba": -4, "America/Winnipeg": -5, "Canada/Central": -5, "America/Edmonton": -6, "Canada/Mountain": -6,
       "America/Yellowknife": -6, "America/Inuvik": -6, "America/Vancouver": -7, "Canada/Pacific": -7}  # hours from UTC in January 2027, after the new clock rules of 2026


def outdated(zone):
    """A warning when the time zone data of this computer does not know the new rules, or ''."""
    if zone.key not in NEW or datetime(2027, 1, 15, tzinfo=zone).utcoffset() == timedelta(hours=NEW[zone.key]):
        return ""
    return (f"the time zone data of this computer is older than the new clock rules of {zone.key}, so times there can be an hour off. "
            'Run: pip install -U tzdata, then repeat the command with PYTHONTZPATH="" in front of it')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("expression")
    p.add_argument("--tz", default="UTC")
    p.add_argument("--from", dest="start", help="2027-03-13 or 2027-03-13T08:00; default now")
    p.add_argument("--count", type=int, default=5)
    a = p.parse_args()
    try:
        zone = ZoneInfo(a.tz)
    except (ZoneInfoNotFoundError, ValueError):
        sys.exit(f"error: unknown time zone {a.tz!r}. On Windows first run: pip install tzdata")
    raw = SHORT.get(a.expression.strip().lower(), a.expression).split()
    if len(raw) != 5 or re.search(r"[LW#?]", re.sub(r"[a-zA-Z]{3}", "", " ".join(raw))):
        sys.exit("error: this is not standard cron with five fields (minute hour day month weekday). Quartz and AWS use other rules.")
    try:
        sets = [field(x, *f) for x, f in zip(raw, FIELDS)]
        start = datetime.fromisoformat(a.start).replace(tzinfo=zone) - timedelta(seconds=1) if a.start else datetime.now(zone)
    except ValueError as e:
        sys.exit(f"error: {e}")
    print(f"{' '.join(raw)}\nRuns {explain(raw, sets)} ({a.tz}).\n")
    times, _ = runs(raw, sets, start, zone, a.count)
    if not times:
        sys.exit("WARNING: this never runs, because the date does not exist")
    print("Next runs:")
    for t in times:
        print(f"  {t:%a %Y-%m-%d %H:%M}" + ("" if a.tz == "UTC" else f"   ({t.astimezone(timezone.utc):%H:%M} UTC)"))
    tips = [x for x in [outdated(zone)] if x]
    if not raw[2].startswith("*") and not raw[4].startswith("*"):
        tips.append("day of the month and weekday are both set: cron runs when EITHER fits, not only when both do")
    for x, size, unit in ((raw[0], 60, "minutes"), (raw[1], 24, "hours")):
        m = re.fullmatch(r"\*/(\d+)", x)
        if m and size % int(m[1]):
            tips.append(f"*/{m[1]} does not divide {size}: the count starts again every {'hour' if size == 60 else 'day'}, so one gap is only {size % int(m[1])} {unit}")
    if raw[0] == "*" and raw[1] != "*":
        tips.append("the minute is *, so it runs 60 times in each of those hours; write 0 to run once")
    if min(sets[2]) > 28 and raw[4].startswith("*"):
        tips.append(f"months without day {min(sets[2])} are skipped")
    year = [datetime(start.year, 1, 1, tzinfo=timezone.utc) + timedelta(hours=i) for i in range(366 * 24)]
    for x, y in zip(year, year[1:]):
        gap = y.astimezone(zone).utcoffset() - x.astimezone(zone).utcoffset()
        if gap:
            wall = y.astimezone(zone).replace(tzinfo=None)
            lost = range((wall - gap).hour * 60, (wall - gap).hour * 60 + int(gap.total_seconds() // 60)) if gap > timedelta(0) else range(wall.hour * 60, wall.hour * 60 + int(-gap.total_seconds() // 60))
            if any(h * 60 + m in lost for h in sets[1] for m in sets[0]):
                tips.append(f"on {wall.date()} the clocks {'jump over' if gap > timedelta(0) else 'repeat'} this time in {a.tz}, so a run may be {'missed' if gap > timedelta(0) else 'doubled'}; run it at another hour or in UTC")
    for x in tips:
        print(f"\nWARNING: {x}")


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
