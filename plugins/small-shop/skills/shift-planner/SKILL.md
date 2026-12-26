---
name: shift-planner
description: "Makes a fair shift schedule for a small team that respects days off, limits and rest between shifts, and shows gaps nobody can fill. Any weekend and closing days. Use for rosters in a shop, clinic, café or hotel."
---

# Shift planner

`scripts/plan_shifts.py` tries hundreds of schedules and keeps the fairest one that breaks no rule. Python 3.9+, no packages.

## Steps

1. Make a table (Excel or CSV) with `name`, and where needed `max_shifts` (for the whole period), `max_week` (in any seven
   days), `days_off` (`tue;2027-01-12`) and `shifts` (the shifts this person may do, such as `morning`). Write weekdays as
   mon, tue, wed, thu, fri, sat, sun.
2. Ask which days the business is closed, which days count as the weekend, how many people each shift needs, and on which
   days it needs more.
3. Run, for example:
   `python scripts/plan_shifts.py team.csv --from 2027-01-04 --to 2027-01-31 --shifts morning,evening --need 1,2 --closed sun -o plan.xlsx`
   - `--need-on sat=2,3` for other numbers on a weekday or a date; repeat it for more days
   - `--weekend fri,sat` where the weekend that is shared out fairly is not Saturday and Sunday
4. Show the plan with the table of shifts per person. If shifts stay open, the script says why; discuss it with the user
   rather than breaking a rule.
5. For another version use `--seed 2`.

Fixed rules: one shift a day per person, no first shift on the day after the last shift, and at most five days in a row
(`--in-a-row` changes that).

## Limits

It balances numbers of shifts, late shifts and weekends. It does not know labor law, religious days, overtime pay or who
works well together: ask about them, and let the person responsible check the plan.
