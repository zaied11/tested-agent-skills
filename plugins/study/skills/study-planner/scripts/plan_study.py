#!/usr/bin/env python3
"""Plan the days until an exam, or until several, with reviews at growing gaps.

  python plan_study.py topics.csv --exam 2027-02-15 --hours 2 --days-off sun
  python plan_study.py topics.xlsx --hours 2 --hours-on sat=4,sun=4 --out plan.xlsx        several exams, from the columns subject and exam

Columns of the Excel, OpenDocument or CSV file: topic, hours, and optionally difficulty (1 to 3), done (hours already studied, or yes), subject, exam (its date)
"""
import argparse
import math
import re
import sys
from datetime import date, timedelta
from decimal import InvalidOperation
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from figures import dates, decimal_comma, number
from files import fields, save

WEEK = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
GAPS, SLOT = (1, 3, 7, 14, 30), 0.25
slots = lambda hours: max(1, round(hours / SLOT))


def plan(topics, days, room_on, last_day):
    """Tasks per day in 15-minute slots, and what found no room. topics: [(name, slots to study, difficulty, subject)]. last_day: {subject: last day for new material}."""
    todo = [[t, n] for t, n, _, _ in sorted(topics, key=lambda x: (last_day[x[3]], -x[2])) if n]
    until = {t: last_day[s] for t, _, _, s in topics}
    review = {t: max(1, math.ceil(n * 0.15)) for t, n, _, _ in topics}
    due, out, lost = [], {}, []
    for day in days:
        full = room = room_on(day)
        tasks = []
        due = sorted(x for x in due if until[x[1]] >= day)
        lost += [x for x in todo if until[x[0]] < day]
        todo = [x for x in todo if until[x[0]] >= day]
        for item in list(due):
            when, topic, step = item
            if when > day or (todo and full - room >= full * 2 / 3):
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
    return out, lost + todo


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("topics")
    p.add_argument("--exam", type=date.fromisoformat, help="the date of the exam, when the file has no column exam")
    p.add_argument("--start", type=date.fromisoformat, default=date.today())
    p.add_argument("--hours", type=float, default=2, help="hours on a normal day")
    p.add_argument("--hours-on", default="", help="other hours on weekdays or dates, such as sat=4,2027-01-15=1")
    p.add_argument("--days-off", default="", help="weekdays or dates, such as sun,2027-01-15")
    p.add_argument("--final-days", type=int, default=2, help="days before every exam for mixed practice")
    p.add_argument("--columns", help='other column names in the file, such as "topic=Thema, hours=Stunden"')
    p.add_argument("--out", "--csv", help="save the plan as .xlsx or .csv, ready for the calendar-file-maker skill")
    a = p.parse_args()
    table = fields(a.topics, ("topic", "hours"), a.columns)
    comma = decimal_comma([r["hours"] for _, r in table], table.mark)
    when, unclear = dates([r.get("exam", "") for _, r in table])
    if unclear:
        sys.exit("error: the exam dates can be read in two ways. Write them as 2027-02-15")
    topics, exams, finished = [], {}, 0
    for (n, r), day in zip(table, when):
        try:
            name, hours, level = r["topic"], float(number(r["hours"], comma)), int(r.get("difficulty") or 2)
            done = r.get("done", "")
            done = 0 if not done or re.fullmatch("no|0", done, re.I) else hours if re.fullmatch("yes|x|✓|✔|true|100 ?%", done, re.I) else float(number(done, comma)) * (hours / 100 if "%" in done else 1)
            assert name and hours > 0
        except (ValueError, InvalidOperation, AssertionError):
            sys.exit(f"error: line {n}: needs a topic and hours above zero; difficulty is 1, 2 or 3; done is a number of hours or yes")
        if r.get("exam") and not day or not (day or a.exam):
            sys.exit(f"error: line {n}: " + (f"cannot read the exam date {r['exam']!r}" if r.get("exam") else "no exam date. Add --exam 2027-02-15 or a column exam"))
        day, subject = day or a.exam, r.get("subject", "")
        if exams.setdefault(subject or str(day) * bool(r.get("exam")), day) != day:
            sys.exit(f"error: line {n}: {subject} has two exam dates, {exams[subject]} and {day}")
        name = f"{subject}, {name}" if subject else name
        if any(t[0] == name for t in topics):
            sys.exit(f"error: line {n}: the topic {name} is in the file twice")
        finished += done >= hours
        topics.append((name, 0 if done >= hours else slots(hours - done), level, subject or str(day) * bool(r.get("exam"))))
    split = lambda text: [x.strip().lower() for x in re.split("[,;]", text) if x.strip()]
    fits = lambda d, x: WEEK[d.weekday()] == x[:3] or str(d) == x
    special = [(k, float(v)) for k, v in (x.split("=") for x in split(a.hours_on))]
    room_on = lambda d: next((slots(h) if h >= SLOT else 0 for k, h in sorted(special, key=lambda x: len(x[0]) < 10) if fits(d, k)), slots(a.hours))
    off, end = split(a.days_off), max(exams.values())
    free = [a.start + timedelta(i) for i in range((end - a.start).days)]
    free = [d for d in free if not any(fits(d, x) for x in off) and d not in exams.values() and room_on(d)]
    final = {}  # day: subjects with an exam soon
    for s, day in exams.items():
        before = [d for d in free if d < day]
        for d in before[-a.final_days:] if a.final_days else []:
            final.setdefault(d, []).append(s)
    days = [d for d in free if d not in final]
    last_day = {s: max((d for d in days if d < min((x for x, who in final.items() if s in who), default=day)), default=date.min) for s, day in exams.items()}
    if not any(n for _, n, _, _ in topics) or not days or a.hours < SLOT:
        sys.exit("error: no topics left, no days before the exam, or less than 15 minutes a day")
    done, missing = plan(topics, days, room_on, last_day)
    if missing:
        total = sum(n for _, n, _, _ in topics)
        print(f"This does not fit: {sum(n for _, n in missing) * SLOT:g} of {total * SLOT:g} study hours find no room before the final days: {', '.join(t for t, _ in missing[:6])}{' ...' * (len(missing) > 6)}.")
        enough = next((n for n in range(1, 49) if not plan(topics, days, lambda d: room_on(d) + n, last_day)[1]), None)
        print(f"{enough * SLOT:g} hours more on every study day would be enough." if enough else "Even 12 hours more a day would not be enough. Topics must go.")
        sys.exit(1)
    rows = [(d, ", ".join(f"{t} ({n * SLOT:g} h)" for t, n in done[d]) or "free, or catch up") for d in days]
    rows += [(d, "mixed practice and old exams, " + (" and ".join(who) if any(who) else "all topics") + f" ({room_on(d) * SLOT:g} h)") for d, who in final.items()]
    rows += [(day, f"EXAM {s}".strip()) for s, day in exams.items()] if len(exams) > 1 else []
    for d, text in sorted(rows):
        print(f"{d:%a} {d}  {text}")
    last = max(d for d in days if any(t.startswith("study") for t, _ in done[d]))
    print(f"\nAll topics are studied once by {last}{f', {finished} finished already' if finished else ''}. "
          + (f"Exam: {end:%a} {end}, {(end - a.start).days} days from the start." if len(exams) == 1 else f"{len(exams)} exams from {min(exams.values())} to {end}."))
    if a.out:
        events = [("Study", d, t) for d, t in sorted(rows) if not t.startswith(("free", "EXAM"))] + [(f"EXAM {s}".strip() if len(exams) > 1 else "EXAM", d, "") for s, d in exams.items()]
        save(a.out, [["title", "start", "notes"], *map(list, events)], "Plan")
        print(f"saved in {a.out}")


if __name__ == "__main__":
    main()
