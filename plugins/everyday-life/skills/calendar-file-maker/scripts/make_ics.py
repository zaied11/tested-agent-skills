#!/usr/bin/env python3
"""Write a calendar file (.ics) from a CSV of events.

  python make_ics.py events.csv --tz America/Sao_Paulo -o events.ics

Columns: title, start (2027-01-05 18:30, or 2027-01-05 for a whole day), end, duration (minutes), location, notes,
repeat (daily, weekly, monthly, yearly, weekly/2, weekly:TU,TH), until (date), remind (minutes before)
"""
import argparse
import calendar
import csv
import hashlib
import io
import re
import sys
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

sys.stdout.reconfigure(encoding="utf-8")
UTC, DAYS = timezone.utc, ["MO", "TU", "WE", "TH", "FR", "SA", "SU"]


def table(f):
    """Rows of a CSV file. Semicolons and tabs work too, and a short row gets empty cells."""
    text = f.read()
    return csv.DictReader(io.StringIO(text, newline=""), delimiter=max(",;\t", key=text.split("\n", 1)[0].count), restval="")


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


def moment(s):
    s = s.strip().replace("T", " ")
    for form in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(s, form)
        except ValueError:
            pass
    return date.fromisoformat(s)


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


def event(row, n, tz):
    get = lambda k: (row.get(k) or "").strip()
    start = moment(get("start"))
    whole = not isinstance(start, datetime)
    end = moment(get("end")) if get("end") else None
    if whole:
        end = (end or start) + timedelta(days=1)
        when = [f"DTSTART;VALUE=DATE:{start:%Y%m%d}", f"DTEND;VALUE=DATE:{end:%Y%m%d}"]
    else:
        if end is not None and not isinstance(end, datetime):
            raise ValueError("end needs a time, like start")
        end = end or start + timedelta(minutes=float(get("duration") or 60))
        when = [f"DTSTART;TZID={tz}:{start:%Y%m%dT%H%M%S}", f"DTEND;TZID={tz}:{end:%Y%m%dT%H%M%S}"]
    if end <= start:
        raise ValueError("the end is not after the start")
    uid = hashlib.sha1(f"{get('title')}|{start}|{n}".encode()).hexdigest()[:24]
    out = ["BEGIN:VEVENT", f"UID:{uid}@calendar-file-maker", f"DTSTAMP:{datetime.now(UTC):%Y%m%dT%H%M%SZ}", *when, f"SUMMARY:{text(get('title'))}"]
    out += [f"{k}:{text(get(c))}" for k, c in (("LOCATION", "location"), ("DESCRIPTION", "notes")) if get(c)]
    if get("repeat"):
        m = re.fullmatch(r"(daily|weekly|monthly|yearly)(?:/(\d+))?(?::([A-Z,]+))?", get("repeat").replace(" ", ""), re.I)
        if not m or (m[3] and not set(m[3].upper().split(",")) <= set(DAYS)):
            raise ValueError(f"cannot read repeat {get('repeat')!r}")
        line = f"RRULE:FREQ={m[1].upper()}" + (f";INTERVAL={m[2]}" if m[2] else "") + (f";BYDAY={m[3].upper()}" if m[3] else "")
        if get("until"):
            stop = date.fromisoformat(get("until"))
            line += f";UNTIL={stop:%Y%m%d}" if whole else f";UNTIL={datetime.combine(stop, time(23, 59, 59), ZoneInfo(tz)).astimezone(UTC):%Y%m%dT%H%M%SZ}"
        out.append(line)
    if get("remind"):
        out += ["BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{text(get('title'))}", f"TRIGGER:-PT{int(get('remind'))}M", "END:VALARM"]
    return start, end, whole, out + ["END:VEVENT"]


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
    p.add_argument("-o", "--out", default="events.ics")
    a = p.parse_args()
    try:
        ZoneInfo(a.tz)
    except (ZoneInfoNotFoundError, ValueError):
        sys.exit(f"error: unknown time zone {a.tz!r}. Use a name such as Europe/Berlin. On Windows first run: pip install tzdata")
    with open(a.file, encoding="utf-8-sig", newline="") as f:
        rows = [r for r in table(f) if any((v or "").strip() for v in r.values() if isinstance(v, str))]
    made = []
    for n, r in enumerate(rows, 2):
        try:
            if not (r.get("title") or "").strip():
                raise ValueError("the title is empty")
            made.append((*event(r, n, a.tz), r))
        except ValueError as e:
            sys.exit(f"error: line {n}: {e}")
    if not made:
        sys.exit("error: no events in the file")
    years = [m[0].year for m in made]
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//tested-agent-skills//calendar-file-maker//EN", "CALSCALE:GREGORIAN"]
    if not all(m[2] for m in made):
        lines += zone_block(a.tz, min(years), max(years))
    lines += [x for m in made for x in m[3]] + ["END:VCALENDAR"]
    with open(a.out, "wb") as f:
        f.write(b"\r\n".join(map(fold, lines)) + b"\r\n")
    for start, end, whole, _, r in sorted(made, key=lambda m: str(m[0])):
        when = f"{start:%a %Y-%m-%d}" + ("" if whole else f" {start:%H:%M}-{end:%H:%M}")
        print(f"{when}  {r['title'].strip()}" + (f"  (repeats {r['repeat'].strip()})" if (r.get("repeat") or "").strip() else ""))
        if (r.get("repeat") or "").lower().startswith("monthly") and start.day > 28:
            print(f"  warning: skips the months that have no day {start.day}")
        zone = ZoneInfo(a.tz)
        if not whole and start.replace(tzinfo=zone).astimezone(UTC).astimezone(zone).replace(tzinfo=None) != start:
            print("  warning: this time does not exist, the clocks jump over it that night")
    print(f"\n{len(made)} events written to {a.out}, time zone {a.tz}")
    if warning := outdated(ZoneInfo(a.tz)):
        print(f"WARNING: {warning}")


if __name__ == "__main__":
    try:
        main()
    except (UnicodeDecodeError, csv.Error):
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
