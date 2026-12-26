#!/usr/bin/env python3
"""Make a fair shift schedule that respects days off and rest.

  python plan_shifts.py team.csv --from 2027-01-04 --to 2027-01-31 --shifts morning,evening --need 1,2 --closed sun -o plan.csv

team.csv: name, and optionally max_shifts, days_off ("tue;2027-01-12"), shifts ("morning")
"""
import argparse
import csv
import io
import random
import sys
from collections import Counter
from datetime import date, timedelta

sys.stdout.reconfigure(encoding="utf-8")
WEEK = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
split = lambda s: [x.strip() for x in (s or "").replace(",", ";").split(";") if x.strip()]


def read(f):
    """Rows of a CSV file. Semicolons and tabs work too, and a short row gets empty cells."""
    text = f.read()
    return csv.DictReader(io.StringIO(text, newline=""), delimiter=max(",;\t", key=text.split("\n", 1)[0].count), restval="")


def off_days(text, where):
    days, dates = set(), set()
    for x in split(text):
        if x.lower()[:3] in WEEK and not x[0].isdigit():
            days.add(WEEK.index(x.lower()[:3]))
        else:
            try:
                dates.add(date.fromisoformat(x))
            except ValueError:
                sys.exit(f"error: {where}: {x!r} is neither a weekday nor a date like 2027-01-12")
    return days, dates


def why_not(p, day, shift, last, plan, count, limit):
    """The rule that keeps person p from this shift, or None."""
    if day.weekday() in p["off"][0] or day in p["off"][1]:
        return "day off"
    if p["shifts"] and shift not in p["shifts"]:
        return "does not do this shift"
    if any(p["name"] in who for who in plan.get(day, {}).values()):
        return "already works that day"
    if count[p["name"]] >= p["max"]:
        return "reached the maximum"
    before = plan.get(day - timedelta(1), {})
    if last and shift == last[0] and p["name"] in before.get(last[1], []):
        return "worked late the day before"
    if all(any(p["name"] in who for who in plan.get(day - timedelta(k), {}).values()) for k in range(1, limit + 1)):
        return f"already {limit} days in a row"


def attempt(team, days, shifts, need, limit, weekend, rng):
    last = (shifts[0], shifts[-1]) if len(shifts) > 1 else None
    plan, open_, count, late, ends = {}, [], Counter(), Counter(), Counter()
    for day in days:
        plan[day] = {s: [] for s in shifts}
        for s in sorted(shifts, key=lambda s: sum(not p["shifts"] or s in p["shifts"] for p in team)):
            for _ in range(need[s]):
                free = [p for p in team if not why_not(p, day, s, last, plan, count, limit)]
                if not free:
                    open_.append((day, s, Counter(why_not(p, day, s, last, plan, count, limit) for p in team)))
                    continue
                key = lambda p: (count[p["name"]] / p["share"], late[p["name"]] if last and s == last[1] else 0,
                                 ends[p["name"]] if day.weekday() in weekend else 0, rng.random())
                name = min(free, key=key)["name"] if rng.random() < 0.9 else rng.choice(free)["name"]
                plan[day][s].append(name)
                count[name] += 1
                late[name] += bool(last and s == last[1])
                ends[name] += day.weekday() in weekend
    spread = lambda c: sum((c[p["name"]] / p["share"]) ** 2 for p in team)
    return (len(open_), 3 * spread(count) + spread(late) + spread(ends)), plan, open_, count, late, ends


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("team")
    p.add_argument("--from", dest="start", type=date.fromisoformat, required=True)
    p.add_argument("--to", dest="end", type=date.fromisoformat, required=True)
    p.add_argument("--shifts", default="morning,evening", help="in the order of the day")
    p.add_argument("--need", default="1", help="people per shift: one number, or one for each shift")
    p.add_argument("--closed", default="", help="weekdays or dates without work, such as sun")
    p.add_argument("--weekend", default="sat,sun", help="days to share out fairly")
    p.add_argument("--in-a-row", type=int, default=5)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--tries", type=int, default=300)
    p.add_argument("-o", "--out")
    a = p.parse_args()
    shifts, need = split(a.shifts), split(a.need)
    need = need * len(shifts) if len(need) == 1 else need
    if len(need) != len(shifts) or not all(x.isdigit() for x in need) or a.end < a.start or len(set(shifts)) != len(shifts):
        sys.exit("error: give one number for --need or one per shift, different shift names, and an end after the start")
    need = dict(zip(shifts, map(int, need)))
    team = []
    with open(a.team, encoding="utf-8-sig", newline="") as f:
        for n, r in enumerate(read(f), 2):
            if not (r.get("name") or "").strip():
                continue
            only = split(r.get("shifts"))
            if set(only) - set(shifts):
                sys.exit(f"error: line {n}: unknown shift {', '.join(set(only) - set(shifts))}")
            most = (r.get("max_shifts") or "").strip()
            if most and not most.isdigit():
                sys.exit(f"error: line {n}: max_shifts must be a whole number")
            team.append({"name": r["name"].strip(), "off": off_days(r.get("days_off"), f"line {n}"), "shifts": only, "max": int(most) if most else 10 ** 6})
    if not team or len({x["name"] for x in team}) != len(team):
        sys.exit("error: the file needs a column 'name' with different names")
    closed, weekend = off_days(a.closed, "--closed"), off_days(a.weekend, "--weekend")[0]
    days = [a.start + timedelta(i) for i in range((a.end - a.start).days + 1)]
    days = [d for d in days if d.weekday() not in closed[0] and d not in closed[1]]
    for x in team:
        x["share"] = max(sum(d.weekday() not in x["off"][0] and d not in x["off"][1] for d in days), 1) / max(len(days), 1)
    rng = random.Random(a.seed)
    _, plan, open_, count, late, ends = min((attempt(team, days, shifts, need, a.in_a_row, weekend, rng) for _ in range(a.tries)), key=lambda t: t[0])
    print(" | ".join(["date", "day", *shifts]))
    table = [[str(d), WEEK[d.weekday()], *(", ".join(plan[d][s]) + (" OPEN" * (need[s] - len(plan[d][s]))) for s in shifts)] for d in days]
    print("\n".join(" | ".join(x.strip() for x in row) for row in table))
    totals = [("shifts", count), *([(shifts[-1], late)] if len(shifts) > 1 else []), ("weekend", ends)]
    print("\n" + " | ".join(["name", *(t for t, _ in totals)]))
    for x in team:
        print(" | ".join([x["name"], *(str(c[x["name"]]) for _, c in totals)]))
    if open_:
        print(f"\n{len(open_)} places stay open:")
        for d, s, reasons in open_[:20]:
            print(f"  {d} {s}: " + ", ".join(f"{n} {why}" for why, n in reasons.most_common()))
    if a.out:
        with open(a.out, "w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows([["date", "day", *shifts], *table])
        print(f"\nwritten to {a.out}")
    sys.exit(1 if open_ else 0)


if __name__ == "__main__":
    try:
        main()
    except (UnicodeDecodeError, csv.Error):
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
