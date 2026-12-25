---
name: shift-planner
description: "Makes a fair shift schedule for a small team that respects days off, limits and rest between shifts, and shows gaps nobody can fill. Use for rosters in a shop, clinic or café, or for جدول مناوبات الموظفين."
---

# Shift planner

`scripts/plan_shifts.py` tries hundreds of schedules and keeps the fairest one that breaks no rule. Python 3.9+, no packages.

## Steps

1. Make a CSV with `name`, and where needed `max_shifts` (for the whole period), `days_off` (`fri;2027-01-12`) and
   `shifts` (the shifts this person may do, such as `morning`).
2. Ask which days the business is closed and how many people each shift needs.
3. Run, for example:
   `python scripts/plan_shifts.py team.csv --from 2027-01-03 --to 2027-01-30 --shifts morning,evening --need 1,2 --closed fri -o plan.csv`
4. Show the plan with the table of shifts per person. If shifts stay open, the script says why; discuss it with the user
   rather than breaking a rule.
5. For another version use `--seed 2`.

Fixed rules: one shift a day per person, no first shift on the day after the last shift, and at most five days in a row
(`--in-a-row` changes that).

## Limits

It balances numbers of shifts, late shifts and weekends. It does not know labor law, overtime pay or who works well
together: let the person responsible check the plan.
