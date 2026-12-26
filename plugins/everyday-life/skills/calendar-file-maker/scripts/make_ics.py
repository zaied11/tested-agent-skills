#!/usr/bin/env python3
"""Write a calendar file (.ics) from a table of events (Excel, OpenDocument or CSV).

  python make_ics.py events.xlsx --tz America/Sao_Paulo -o events.ics

Columns: title, start (2027-01-05 18:30, or 2027-01-05 for a whole day; or two columns date and time), end (a date, a time or both),
duration (90, 1:30 or 1.5 h), location, notes, url, remind (30 or 2h or 1d before), tz (the zone of this event) and end_tz (where a flight lands)
repeat: daily, weekly, monthly, yearly, weekdays, weekly/2 (every second week), weekly:TU,TH, monthly:2TU (second Tuesday), monthly:-1FR (last Friday),
monthly:last (last day); until (last date) or times (how many); skip (dates without it, such as holidays: 2027-02-16; 2027-03-02)
"""
import argparse
import calendar
import hashlib
import re
import sys
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from figures import apart, clock, dates
from files import fields

UTC, DAYS = timezone.utc, ["MO", "TU", "WE", "TH", "FR", "SA", "SU"]


def text(s):
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\r", "").replace("\n", "\\n")


def fold(line):
    """Lines may be 75 bytes long; longer ones continue after a line break and a space."""
    out, cur = [], b""
    for ch in line:
        b = ch.encode()
        if len(cur) + len(b) > (75 if not out else 74):
            out.append(cur)
            cur = b""
        cur += b
    return b"\r\n ".join([*out, cur])


def lasting(text, unit="m"):
    """Minutes of 90, 1:30, 1h30, 1.5 h, 2 days."""
    t = text.casefold().replace(",", ".").strip()
    if m := re.fullmatch(r"(\d+)\s*[:h]\s*(\d{1,2})(?::00)?\s*(?:m|min)?", t):
        return 60 * int(m[1]) + int(m[2])
    if m := re.fullmatch(r"(\d+(?:\.\d+)?)\s*(m|min|mins|minutes?|h|hrs?|hours?|d|days?|w|weeks?)?", t):
        return round(float(m[1]) * {"m": 1, "h": 60, "d": 1440, "w": 10080}[(m[2] or unit)[0]])
    raise ValueError(f"cannot read the time span {text!r}. Write 90, 1:30 or 2h")


def changes(zone, year):
    """Clock changes of a year as (wall time before the change, offset before, offset after, summer time?)."""
    at, out = datetime(year, 1, 1, tzinfo=UTC), []
    was = at.astimezone(zone).utcoffset()
    while at.year == year:
        at += timedelta(hours=1)
        now = at.astimezone(zone)
        if now.utcoffset() != was:
            out.append((at.replace(tzinfo=None) + was, was, now.utcoffset(), bool(now.dst())))
            was = now.utcoffset()
    return out


def rule(d):
    last = d.day + 7 > calendar.monthrange(d.year, d.month)[1]
    return d.month, -1 if last else (d.day - 1) // 7 + 1, DAYS[d.weekday()], d.time()


def zone_block(name, first, last):
    zone = ZoneInfo(name)
    sign = lambda d: f"{'-' if d < timedelta(0) else '+'}{abs(d) // timedelta(hours=1):02}{abs(d) // timedelta(minutes=1) % 60:02}"
    out, seen = ["BEGIN:VTIMEZONE", f"TZID:{name}"], {y: changes(zone, y) for y in range(first - 1, last + 6)}
    start = seen[first - 1]
    if not any(seen.values()):
        off = sign(datetime(first, 1, 1, tzinfo=zone).utcoffset())
        out += ["BEGIN:STANDARD", "DTSTART:19700101T000000", f"TZOFFSETFROM:{off}", f"TZOFFSETTO:{off}", "END:STANDARD"]
    elif start and all([rule(c[0]) for c in v] == [rule(c[0]) for c in start] for v in seen.values()):
        for at, before, after, summer in start:
            month, nth, day, _ = rule(at)
            kind = "DAYLIGHT" if summer else "STANDARD"
            out += [f"BEGIN:{kind}", f"DTSTART:{at:%Y%m%dT%H%M%S}", f"TZOFFSETFROM:{sign(before)}", f"TZOFFSETTO:{sign(after)}",
                    f"RRULE:FREQ=YEARLY;BYMONTH={month};BYDAY={nth}{day}", f"END:{kind}"]
    else:
        off = datetime(first - 1, 1, 1, tzinfo=zone).utcoffset()
        out += ["BEGIN:STANDARD", f"DTSTART:{first - 1}0101T000000", f"TZOFFSETFROM:{sign(off)}", f"TZOFFSETTO:{sign(off)}", "END:STANDARD"]
        for at, before, after, summer in (c for v in seen.values() for c in v):
            kind = "DAYLIGHT" if summer else "STANDARD"
            out += [f"BEGIN:{kind}", f"DTSTART:{at:%Y%m%dT%H%M%S}", f"TZOFFSETFROM:{sign(before)}", f"TZOFFSETTO:{sign(after)}", f"END:{kind}"]
    return out + ["END:VTIMEZONE"]


def falls(day, start, kind, every, on):
    """Does a rule that begins on start give this day? on: ["TU", "TH"], ["2TU"], ["LAST"] or []."""
    if kind == "daily":
        return (day - start).days % every == 0
    if kind == "weekly":
        return (day - timedelta(day.weekday()) - start + timedelta(start.weekday())).days // 7 % every == 0 and DAYS[day.weekday()] in (on or [DAYS[start.weekday()]])
    if kind == "yearly":
        return (day.month, day.day) == (start.month, start.day) and (day.year - start.year) % every == 0
    last = calendar.monthrange(day.year, day.month)[1]
    if (12 * (day.year - start.year) + day.month - start.month) % every:
        return False
    if not on or on == ["LAST"]:
        return day.day == (last if on else start.day)
    nth = int(on[0][:-2])
    return DAYS[day.weekday()] == on[0][-2:] and (last - day.day if nth < 0 else day.day - 1) // 7 + 1 == abs(nth)


RULE = re.compile(r"(daily|weekdays|weekly|monthly|yearly)(?:/(\d+))?(?::([A-Z,]+|-?[1-5](?:MO|TU|WE|TH|FR|SA|SU)|LAST))?", re.I)


def event(get, day, at, end_day, end_at, until, skip, n):
    """(start, end, whole day?, lines, last date of a repeated event) of one event. day and at: its date and minutes after midnight."""
    whole, tz, end_of = at is None, get("tz"), None
    midnight = datetime.combine(day, time())
    if whole:
        start, end = day, (end_day or day) + timedelta(days=1)
        if get("duration"):
            end = day + timedelta(minutes=max(1440, lasting(get("duration"))))
        when = [f"DTSTART;VALUE=DATE:{start:%Y%m%d}", f"DTEND;VALUE=DATE:{end:%Y%m%d}"]
    else:
        start = midnight + timedelta(minutes=at)
        if end_day and end_at is None:
            raise ValueError("end needs a time, like start")
        if end_at is None:
            end = start + timedelta(minutes=lasting(get("duration") or "60"))
        else:
            end = datetime.combine(end_day or day, time()) + timedelta(minutes=end_at)
            if not end_day and end <= start:  # 22:00 to 02:00
                end += timedelta(days=1)
        away = get("end_tz") or tz
        when = [f"DTSTART;TZID={tz}:{start:%Y%m%dT%H%M%S}", f"DTEND;TZID={away}:{end:%Y%m%dT%H%M%S}"]
    if whole and end <= start or not whole and end.replace(tzinfo=ZoneInfo(get("end_tz") or tz)) <= start.replace(tzinfo=ZoneInfo(tz)):
        raise ValueError("the end is not after the start")
    uid = hashlib.sha1(f"{get('title')}|{start}|{n}".encode()).hexdigest()[:24]
    out = ["BEGIN:VEVENT", f"UID:{uid}@calendar-file-maker", f"DTSTAMP:{datetime.now(UTC):%Y%m%dT%H%M%SZ}", *when, f"SUMMARY:{text(get('title'))}"]
    out += [f"{k}:{text(get(c))}" for k, c in (("LOCATION", "location"), ("DESCRIPTION", "notes")) if get(c)] + [f"URL:{get('url')}"] * bool(get("url"))
    if get("repeat"):
        m = RULE.fullmatch(get("repeat").replace(" ", ""))
        kind, every, on = (m[1].lower(), int(m[2] or 1), [x for x in (m[3] or "").upper().split(",") if x]) if m else ("", 1, [])
        if not m or not every or on and not (kind == "weekly" and set(on) <= set(DAYS) or kind == "monthly" and (on == ["LAST"] or on[0][0] in "-12345")):
            raise ValueError(f"cannot read repeat {get('repeat')!r}")
        if kind == "weekdays":
            kind, on = "weekly", DAYS[:5]
        if until and get("times"):
            raise ValueError("give until or times, not both")
        if not falls(day, day, kind, every, on):
            raise ValueError(f"the first date, {day:%A} {day}, does not follow the rule {get('repeat')}. Start with the first real date")
        line = f"RRULE:FREQ={kind.upper()}" + (f";INTERVAL={every}" if every > 1 else "") + (";BYMONTHDAY=-1" if on == ["LAST"] else f";BYDAY={','.join(on)}" if on else "")
        skip = sorted({d for d in skip if d >= day and falls(d, day, kind, every, on)})
        end_of = until or date.max if not get("times") else None
        if get("times"):  # ten lessons stay ten lessons when a holiday takes one of them
            left, raw, d = int(get("times")), 0, day
            while left > 0 and raw < 5000:
                if falls(d, day, kind, every, on):
                    raw, left, end_of = raw + 1, left - (d not in skip), d
                d += timedelta(days=1)
            line += f";COUNT={raw}"
            skip = [d for d in skip if d <= end_of]
        elif until:
            line += f";UNTIL={until:%Y%m%d}" if whole else f";UNTIL={datetime.combine(until, time(23, 59, 59), ZoneInfo(tz)).astimezone(UTC):%Y%m%dT%H%M%SZ}"
            while end_of > day and (end_of in skip or not falls(end_of, day, kind, every, on)):
                end_of -= timedelta(days=1)
        out.append(line)
        out += [f"EXDATE;VALUE=DATE:{d:%Y%m%d}" if whole else f"EXDATE;TZID={tz}:{datetime.combine(d, start.time()):%Y%m%dT%H%M%S}" for d in skip]
    elif until or get("times"):
        raise ValueError("until and times need something in the column repeat")
    if get("remind"):
        out += ["BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{text(get('title'))}", f"TRIGGER:-PT{lasting(get('remind'))}M", "END:VALARM"]
    return start, end, whole, out + ["END:VEVENT"], end_of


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
    p.add_argument("file")
    p.add_argument("--tz", required=True, help="for example America/Sao_Paulo or Asia/Tokyo")
    p.add_argument("--month-first", action="store_true", default=None, help="05/01 is 1 May")
    p.add_argument("--day-first", dest="month_first", action="store_false", help="05/01 is 5 January")
    p.add_argument("--skip", default="", help="dates on which no repeated event takes place, such as public holidays: 2027-02-16; 2027-03-02")
    p.add_argument("--columns", help='other column names in the file, such as "title=Titel, start=Beginn"')
    p.add_argument("-o", "--out", default="events.ics")
    a = p.parse_args()
    rows = [(n, {**r, "tz": r.get("tz") or a.tz}) for n, r in fields(a.file, ("title",), a.columns)]
    for name in {x for _, r in rows for x in (r["tz"], r.get("end_tz")) if x}:
        try:
            ZoneInfo(name)
        except (ZoneInfoNotFoundError, ValueError, OSError):
            sys.exit(f"error: unknown time zone {name!r}. Use a name such as Europe/Berlin. On Windows first run: pip install tzdata")
    if not {"start", "date"} & set(rows[0][1]):
        sys.exit(f"error: the file needs a column start, or date and time. It has: {', '.join(rows[0][1])}")
    # All dates of the file are read together, because 05/01 is only clear next to 17/01.
    cells = {}
    for i, (_, r) in enumerate(rows):
        first, last = r.get("start") or r.get("date", ""), r.get("end", "")
        cells[i, "start"], cells[i, "end"], cells[i, "until"] = apart(first), apart(last), (r.get("until", ""), "")
        for k, d in enumerate(x for x in re.split(r"[;\n]|,(?=\s*\d{4}-)|(?<=\d{4}),", r.get("skip", "") + ";" + a.skip) if x.strip()):
            cells[i, "skip", k] = (d.strip(), "")
    read, unclear = dates([d for d, _ in cells.values()], a.month_first)
    if unclear:
        odd = next(d for (d, _), x in zip(cells.values(), read) if d and not re.match(r"\d{4}", d))
        sys.exit(f"error: the date {odd} can be read in two ways. Write dates as 2027-01-05, or add --day-first or --month-first")
    day_of = dict(zip(cells, read))
    made = []
    for i, (n, r) in enumerate(rows):
        get = lambda k: r.get(k, "")
        try:
            if not get("title"):
                raise ValueError("the title is empty")
            for k in ("start", "end", "until"):
                if cells[i, k][0] and not day_of[i, k]:
                    raise ValueError(f"cannot read the date {cells[i, k][0]!r}. Write it as 2027-01-05 18:30")
            if not day_of[i, "start"]:
                raise ValueError("the start is empty")
            hour = lambda text: clock(text) if text else None
            at, stop = (hour(cells[i, k][1] or get(other)) for k, other in (("start", "time"), ("end", "end_time")))
            for text_, got in ((cells[i, "start"][1] or get("time"), at), (cells[i, "end"][1] or get("end_time"), stop)):
                if text_ and got is None:
                    raise ValueError(f"cannot read the time {text_!r}. Write it as 18:30")
            skip = [d for k, d in day_of.items() if k[:2] == (i, "skip")]
            if None in skip:
                raise ValueError("cannot read a date in skip. Write 2027-02-16; 2027-03-02")
            made.append((*event(get, day_of[i, "start"], at, day_of[i, "end"], stop, day_of[i, "until"], skip, n), r))
        except (ValueError, OverflowError) as e:
            sys.exit(f"error: line {n}: {e}")
    years, zones = [m[0].year for m in made], sorted({z for m in made if not m[2] for z in (m[5]["tz"], m[5].get("end_tz")) if z})
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//tested-agent-skills//calendar-file-maker//EN", "CALSCALE:GREGORIAN"]
    for z in zones:
        lines += zone_block(z, min(years), max(years))
    lines += [x for m in made for x in m[3]] + ["END:VCALENDAR"]
    with open(a.out, "wb") as f:
        f.write(b"\r\n".join(map(fold, lines)) + b"\r\n")
    for start, end, whole, _, last, r in sorted(made, key=lambda m: str(m[0])):
        days = (end - timedelta(days=1) if whole else end.date()) - (start if whole else start.date())
        when = f"{start:%a %Y-%m-%d}" + ("" if whole else f" {start:%H:%M}-{end:%H:%M}") + (f" (+{days.days} day{'s' * (days.days > 1)})" if days.days else "")
        zone, away = ZoneInfo(r["tz"]), r.get("end_tz")
        print(f"{when}  {r['title']}" + (f"  (repeats {r['repeat']}{', ' + r['times'] + ' times' if r.get('times') else ''}, {'without an end' if last == date.max else f'last on {last:%a %Y-%m-%d}'})" if last else "")
              + (f"  [{r['tz']}{' to ' + away if away else ''}]" if not whole and (r["tz"] != a.tz or away) else ""))
        if r.get("repeat", "").lower() == "monthly" and start.day > 28:
            print(f"  warning: skips the months that have no day {start.day}. For the last day of every month write monthly:last")
        if not whole and start.replace(tzinfo=zone).astimezone(UTC).astimezone(zone).replace(tzinfo=None) != start:
            print("  warning: this time does not exist, the clocks jump over it that night")
    print(f"\n{len(made)} events written to {a.out}, time zone {a.tz}")
    for warning in filter(None, (outdated(ZoneInfo(z)) for z in zones)):
        print(f"WARNING: {warning}")


if __name__ == "__main__":
    main()
