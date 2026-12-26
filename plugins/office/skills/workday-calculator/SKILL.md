---
name: workday-calculator
description: "Counts working days between two dates or finds the date N working days later, with the weekend and the public holidays of any country. Use for deadlines, delivery dates, notice periods, visas or invoices."
---

# Workday calculator

`scripts/workdays.py` counts exactly and says how it counted. Python 3.9+, no packages.

## Steps

1. Ask for the country, or the weekend and the public holidays in the period. Look the holidays up for that country and
   region; do not list them from memory, because religious holidays move and governments add days.
2. Run one of these:
   - `python scripts/workdays.py between 2027-01-04 2027-02-01 --holidays 2027-01-06`
   - `python scripts/workdays.py add 2027-01-04 10 --holidays holidays.txt`; a negative number goes back: `add 2027-02-01 -5`
   - `python scripts/workdays.py add 2027-01-31 3 --unit months` for notice periods and deadlines in `days`, `weeks`, `months`
     or `years`. It also names the end of that month and the next working day.
   - `python scripts/workdays.py table leave.csv --holidays holidays.txt --out leave-days.xlsx` for a list of absences or
     projects (Excel or CSV) with the columns `start` and `end`
3. Add what differs in that country: `--weekend fri,sat` or `--weekend sun` for a six-day week, `--worked 2027-02-20` for a
   day of the weekend that is worked to make up for a holiday, as in China or Hungary, `--half 2026-12-24` for half days.
   `--holidays`, `--worked` and `--half` take dates or a file: a list, a table or a calendar (`.ics`).
4. Say how the days were counted. Most mistakes come from counting the first day or not, so quote the sentence the script
   prints.

For a legal deadline, tell the user to confirm the counting rule in the contract or law: some count calendar days, start
on the next day, or move a deadline that falls on a weekend.
