#!/usr/bin/env python3
"""Make a fair shift schedule that respects days off and rest.

  python plan_shifts.py team.csv --from 2027-01-04 --to 2027-01-31 --shifts morning,evening --need 1,2 --closed sun -o plan.xlsx
  python plan_shifts.py team.csv --from 2027-01-04 --to 2027-01-31 --need 1,2 --need-on sat=2,3 --need-on 2027-01-15=0,1

team (Excel, OpenDocument or CSV): name, and optionally max_shifts, max_week (in any seven days), days_off ("tue;2027-01-12"), shifts ("morning")
"""
import argparse
import random
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from files import fields, save

WEEK = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
split = lambda s: [x.strip() for x in (s or "").replace(",", ";").split(";") if x.strip()]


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
    if sum(p["name"] in who for k in range(1, 7) for who in plan.get(day - timedelta(k), {}).values()) >= p["week"]:
        return "reached the maximum for seven days"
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
            for _ in range(need(day, s)):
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
    p.add_argument("--need-on", action="append", default=[], metavar="sat=2,3", help="other numbers for a weekday or a date; may be repeated")
    p.add_argument("--closed", default="", help="weekdays or dates without work, such as sun")
    p.add_argument("--weekend", default="sat,sun", help="days to share out fairly")
    p.add_argument("--in-a-row", type=int, default=5)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--tries", type=int, default=300)
    p.add_argument("-o", "--out")
    a = p.parse_args()
    shifts = split(a.shifts)

    def numbers(text):
        """{shift: people} from "2" or "1,2"."""
        n = split(text) * (len(shifts) if len(split(text)) == 1 else 1)
        if len(n) != len(shifts) or not all(x.isdigit() for x in n):
            sys.exit(f"error: {text!r}: give one number of people, or one for each of the {len(shifts)} shifts")
        return dict(zip(shifts, map(int, n)))
    if a.end < a.start or len(set(shifts)) != len(shifts) or not shifts:
        sys.exit("error: the shifts need different names, and the end must come after the start")
    usual, special = numbers(a.need), []
    for text in a.need_on:
        when, _, n = text.partition("=")
        special.append((off_days(when, "--need-on"), numbers(n)))
    special.sort(key=lambda x: not x[0][1])  # a date counts more than a weekday
    need = lambda day, shift: next((n[shift] for (week, dates), n in special if day in dates or day.weekday() in week), usual[shift])
    team = []
    for n, r in fields(a.team, ("name",)):
        if not r["name"]:
            continue
        only = [next((s for s in shifts if s.casefold() == x.casefold()), x) for x in split(r.get("shifts"))]
        if set(only) - set(shifts):
            sys.exit(f"error: line {n}: unknown shift {', '.join(set(only) - set(shifts))}")
        most, week = r.get("max_shifts", ""), r.get("max_week", "")
        if not all(x.isdigit() for x in (most, week) if x):
            sys.exit(f"error: line {n}: max_shifts and max_week must be whole numbers")
        team.append({"name": r["name"], "off": off_days(r.get("days_off"), f"line {n}"), "shifts": only, "max": int(most) if most else 10 ** 6, "week": int(week) if week else 7})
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
    table = [[str(d), WEEK[d.weekday()], *(", ".join(plan[d][s]) + (" OPEN" * (need(d, s) - len(plan[d][s]))) for s in shifts)] for d in days]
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
        head, book = ["date", "day", *shifts], a.out.lower().endswith(".xlsx")
        sums = [[], ["name", *(t for t, _ in totals)], *([x["name"], *(c[x["name"]] for _, c in totals)] for x in team)]
        save(a.out, [head, *([d, *row[1:]] for d, row in zip(days, table)), *sums] if book else [head, *table], "Plan")
        print(f"\nsaved in {a.out}")
    sys.exit(1 if open_ else 0)


if __name__ == "__main__":
    main()
