#!/usr/bin/env python3
"""Find meeting times across time zones.

  python find_time.py --date 2027-03-24 --minutes 45 "Ana=Sao Paulo" "Ravi=Mumbai:10-19:sun" "Amira=Dubai:9-17" "Sam=New York:8-16"

Each person: name=city, country or zone[:from-to[:weekend days]]      hours like 8:30-16 are written 8.5-16
"""
import argparse
import difflib
import re
import sys
import unicodedata
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, available_timezones

sys.stdout.reconfigure(encoding="utf-8")
WEEK = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


SEVERAL = "australia brazil canada mexico russia indonesia usa us unitedstates unitedstatesofamerica america drcongo democraticrepublicofthecongo georgia".split()
plain = lambda text: re.sub(r"[\W_]+", "", unicodedata.normalize("NFKD", text).lower())  # São Paulo, Sao_Paulo and sao paulo are one


NEW = {"Africa/Casablanca": 0, "Africa/El_Aaiun": 0, "America/Havana": -4, "Cuba": -4, "America/Winnipeg": -5, "Canada/Central": -5, "America/Edmonton": -6, "Canada/Mountain": -6,
       "America/Yellowknife": -6, "America/Inuvik": -6, "America/Vancouver": -7, "Canada/Pacific": -7}  # hours from UTC in January 2027, after the new clock rules of 2026


def outdated(zone):
    """A warning when the time zone data of this computer does not know the new rules, or ''."""
    if zone.key not in NEW or datetime(2027, 1, 15, tzinfo=zone).utcoffset() == timedelta(hours=NEW[zone.key]):
        return ""
    return (f"the time zone data of this computer is older than the new clock rules of {zone.key}, so times there can be an hour off. "
            'Run: pip install -U tzdata, then repeat the command with PYTHONTZPATH="" in front of it')


def zone(name):
    zones = available_timezones()
    if not zones:
        sys.exit("error: no time zone data on this computer. Run: pip install tzdata")
    want = plain(name)
    if want in SEVERAL:
        sys.exit(f"error: {name.strip()} has several time zones, or is the name of two places. Name the city, or the zone such as America/Chicago")
    places = {plain(z.split("/")[-1]): z for z in sorted(zones, reverse=True) if "/" in z and not z.startswith(("Etc/", "US/", "SystemV/"))}
    for line in Path(__file__).with_name("places.txt").read_text(encoding="utf-8").splitlines():
        z, _, names = line.partition(": ")
        places.update({plain(n): z for n in names.split()})
    hit = next((z for z in zones if plain(z) == want), None) or places.get(want)
    if not hit:
        near = [f"{n} ({places[n]})" for n in difflib.get_close_matches(want, places, 3, 0.75)]
        sys.exit(f"error: no time zone for {name.strip()!r}" + (f"; did you mean {', '.join(near)}?" if near else ". Name the zone of the nearest large city, such as Asia/Kolkata or America/Chicago"))
    return ZoneInfo(hit)


def person(text):
    try:
        name, rest = text.split("=", 1)
        parts = rest.split(":")
        low, high = (float(x) for x in (parts[1] if len(parts) > 1 and parts[1] else "9-17").split("-"))
        weekend = [WEEK.index(x.strip().lower()[:3]) for x in (parts[2] if len(parts) > 2 else "sat,sun").split(",") if x.strip()]
        assert 0 <= low < high <= 24
    except (ValueError, AssertionError):
        sys.exit(f"error: cannot read {text!r}. Write it like \"Ravi=Mumbai:10-19:sun\"")
    return name.strip(), zone(parts[0]), low, high, weekend


def stretch(p, start, end):
    """Minutes outside this person's hours; a weekend counts in full."""
    _, z, low, high, weekend = p
    a, b = start.astimezone(z), end.astimezone(z)
    if a.weekday() in weekend:
        return 1000
    day = datetime.combine(a.date(), time(), z)
    at = lambda t: (t.replace(tzinfo=None) - day.replace(tzinfo=None)).total_seconds() / 60
    return max(low * 60 - at(a), 0) + max(at(b) - high * 60, 0)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("people", nargs="+")
    p.add_argument("--date", type=date.fromisoformat, required=True)
    p.add_argument("--minutes", type=int, default=60)
    a = p.parse_args()
    team = [person(x) for x in a.people]
    if len(team) < 2 or not 5 <= a.minutes <= 720:
        sys.exit("error: name at least two people and a length from 5 to 720 minutes")
    first = datetime.combine(a.date, time(), team[0][1]).astimezone(timezone.utc)
    length, options = timedelta(minutes=a.minutes), []
    for i in range(96):
        start = first + timedelta(minutes=15 * i)
        options.append((start, [stretch(x, start, start + length) for x in team]))
    print("time zones: " + ", ".join(f"{x[0]} {x[1].key}" for x in team) + "\n")
    for warning in dict.fromkeys(filter(None, (outdated(x[1]) for x in team))):
        print(f"WARNING: {warning}\n")
    show = lambda t, x: f"{x[0]} {t.astimezone(x[1]):%a %H:%M}"
    good = [s for s, off in options if not any(off)]
    if good:
        runs, cur = [], [good[0]]
        for s in good[1:]:
            if s - cur[-1] == timedelta(minutes=15):
                cur.append(s)
            else:
                runs.append(cur)
                cur = [s]
        print(f"{a.minutes} minutes fit everybody's hours. The meeting can start:\n")
        for r in [*runs, cur]:
            print("  from " + ", ".join(show(r[0], x) for x in team))
            if len(r) > 1:
                print("  to   " + ", ".join(show(r[-1], x) for x in team))
    else:
        print("No time fits everybody's hours. The least uncomfortable ones:\n")
        best = sorted((o for o in options if o[0].minute % 30 == 0), key=lambda o: (max(o[1]), sum(o[1]), o[0]))[:4]
        for s, off in best:
            print("  " + ", ".join(show(s, x) for x in team))
            print("     " + "; ".join(f"{x[0]}: {'weekend' if m >= 1000 else f'{m:.0f} minutes outside the usual hours'}" for x, m in zip(team, off) if m))
    noon = datetime.combine(a.date, time(12))
    for x in team:
        for days in range(1, 22):
            d = noon + timedelta(days=days)
            if d.replace(tzinfo=x[1]).utcoffset() != noon.replace(tzinfo=x[1]).utcoffset():
                print(f"\nnote: the clocks change for {x[0]} on {d.date()}, so a weekly meeting moves by an hour for some people")
                break
    sys.exit(0 if good else 1)


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
