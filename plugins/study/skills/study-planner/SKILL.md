---
name: study-planner
description: "Makes a day-by-day study plan up to one or several exams, with reviews at growing gaps, days off and a final revision, and says honestly when the time is not enough. Use for school, university, language or driving exams."
---

# Study planner

`scripts/plan_study.py` fills the days until an exam: hard topics first, each topic reviewed after 1, 3, 7, 14 and 30 days,
and the last days kept for mixed practice. Python 3.9+, no packages.

## Steps

1. Ask for the dates of the exams, the hours the user can really study on a normal day and at the weekend, and the days
   off: weekdays, holidays, working days.
2. List the topics in a table (Excel or CSV): `topic, hours, difficulty` (difficulty 1 to 3, may be empty). For several
   exams add `subject` and `exam` (its date). If the user cannot estimate the hours, use 1 hour per 10 textbook pages and
   say that this is a guess.
3. Run `python scripts/plan_study.py topics.csv --exam 2027-02-15 --hours 2 --hours-on sat=4 --days-off sun,2027-01-15`.
   With several exams leave out `--exam`; the nearest exam comes first.
4. If the plan does not fit, the script names the hours that are missing. Offer the three real choices: more hours, fewer
   topics, or less time per topic. Do not squeeze the plan silently.
5. Tell the user how to review: close the book, write down what they remember, then check.

`--out plan.xlsx` (or `.csv`) saves `title, start, notes`. If the calendar-file-maker skill is installed too, it makes a
calendar from it. When days are missed, add a column `done` with the hours that are studied already (or `yes`) and run it
again: the plan starts today with what is left.
