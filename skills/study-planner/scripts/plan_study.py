#!/usr/bin/env python3
"""Plan the days until an exam, with reviews at growing gaps.

  python plan_study.py topics.csv --exam 2027-02-15 --hours 2 --days-off fri

topics.csv: topic, hours, difficulty (1 to 3, optional)
"""
import argparse
import csv
import io
import math
import sys
from datetime import date, timedelta

sys.stdout.reconfigure(encoding="utf-8")
WEEK = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
GAPS, SLOT = (1, 3, 7, 14, 30), 0.25
slots = lambda hours: max(1, round(hours / SLOT))


def table(f):
    """Rows of a CSV file. Semicolons and tabs work too, and a short row gets empty cells."""
    text = f.read()
    return csv.DictReader(io.StringIO(text, newline=""), delimiter=max(",;\t", key=text.split("\n", 1)[0].count), restval="")


def plan(topics, days, per_day):
    """Tasks per day in 15-minute slots, and the study slots that found no room."""
    todo = [[t, slots(h)] for t, h, _ in sorted(topics, key=lambda x: -x[2])]
    review = {t: max(1, math.ceil(slots(h) * 0.15)) for t, h, _ in topics}
    due, out = [], {}
    for day in days:
        room, tasks = per_day, []
        due.sort()
        for item in list(due):
            when, topic, step = item
            if when > day or (todo and per_day - room >= per_day * 2 / 3):
                break
            if review[topic] <= room:
                tasks.append((f"review: {topic}", review[topic]))
                room -= review[topic]
                due.remove(item)
                if step + 1 < len(GAPS):
                    due.append((day + timedelta(GAPS[step + 1] - GAPS[step]), topic, step + 1))
        while todo and room:
            n = min(room, todo[0][1])
            tasks.append((f"study: {todo[0][0]}", n))
            room -= n
            todo[0][1] -= n
            if not todo[0][1]:
                due.append((day + timedelta(GAPS[0]), todo.pop(0)[0], 0))
        out[day] = tasks
    return out, sum(n for _, n in todo)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("topics")
    p.add_argument("--exam", type=date.fromisoformat, required=True)
    p.add_argument("--start", type=date.fromisoformat, default=date.today())
    p.add_argument("--hours", type=float, default=2, help="hours on a normal day")
    p.add_argument("--days-off", default="", help="weekdays or dates, such as fri,2027-01-15")
    p.add_argument("--final-days", type=int, default=2, help="days before the exam for mixed practice")
    p.add_argument("--csv")
    a = p.parse_args()
    topics = []
    with open(a.topics, encoding="utf-8-sig", newline="") as f:
        for n, r in enumerate(table(f), 2):
            try:
                topics.append((r["topic"].strip(), float(r["hours"].replace(",", ".")), int(r.get("difficulty") or 2)))
                assert topics[-1][0] and topics[-1][1] > 0
            except (KeyError, ValueError, AttributeError, AssertionError):
                sys.exit(f"error: line {n}: needs a topic and hours above zero; difficulty is 1, 2 or 3")
    off = [x.strip().lower() for x in a.days_off.split(",") if x.strip()]
    free = [a.start + timedelta(i) for i in range((a.exam - a.start).days)]
    free = [d for d in free if WEEK[d.weekday()] not in [x[:3] for x in off] and str(d) not in off]
    final = free[-a.final_days:] if a.final_days else []
    days = free[:len(free) - len(final)]
    if not topics or not days or a.hours < SLOT:
        sys.exit("error: no topics, no days before the exam, or less than 15 minutes a day")
    done, missing = plan(topics, days, slots(a.hours))
    if missing:
        print(f"This does not fit: {missing * SLOT:g} of {sum(slots(h) for _, h, _ in topics) * SLOT:g} study hours find no room before {final[0] if final else a.exam}.")
        enough = next((n for n in range(slots(a.hours) + 1, 49) if not plan(topics, days, n)[1]), None)
        print(f"{enough * SLOT:g} hours a day would be enough." if enough else "Even 12 hours a day would not be enough. Topics must go.")
        sys.exit(1)
    rows = [(d, ", ".join(f"{t} ({n * SLOT:g} h)" for t, n in done[d]) or "free, or catch up") for d in days]
    rows += [(d, f"mixed practice and old exams, all topics ({a.hours:g} h)") for d in final]
    for d, text in rows:
        print(f"{d:%a} {d}  {text}")
    last = max(d for d in days if any(t.startswith("study") for t, _ in done[d]))
    print(f"\nAll topics are studied once by {last}. Exam: {a.exam:%a} {a.exam}, {(a.exam - a.start).days} days from the start.")
    if a.csv:
        with open(a.csv, "w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows([["title", "start", "notes"], *(["Study", d, t] for d, t in rows if not t.startswith("free")), ["EXAM", a.exam, ""]])


if __name__ == "__main__":
    try:
        main()
    except (UnicodeDecodeError, csv.Error):
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
