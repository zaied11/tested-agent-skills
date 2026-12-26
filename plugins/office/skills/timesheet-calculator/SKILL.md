---
name: timesheet-calculator
description: "Adds up working times exactly: breaks, shifts past midnight, overtime by day or week, night and weekend hours, the balance against agreed hours, and the pay. Use for timesheets, freelancers, shift work or checking a payslip."
---

# Timesheet calculator

Adding hours and minutes in the head goes wrong. `scripts/hours.py` does it to the minute. Python 3.9+, no packages.

## Steps

1. Take the user's table (Excel, OpenDocument or CSV), or type their notes into one: `date, start, end, break`, and when
   needed `name` for several people and any other column, such as `project`. An end before the start means the next morning.
   Times can be written as 18:30, 18.30, 6:30 PM or 1830. Copy the times twice from a photo.
2. Run `python scripts/hours.py times.csv`. Add what the contract says; ask, do not assume:
   - `--overtime-day 8`, `--overtime-week 40`, `--overtime-rate 1.5`
   - `--night 22-6 --night-extra 25`, `--weekend fri,sat --weekend-extra 50`, `--holidays 2027-01-06`
   - `--pay 15.50` for the money, `--target-week 38.5` for the balance of a time account
   - `--auto-break 6=30,9=45` when the employer takes off a break by itself, `--round 15` when times are rounded
   - `--by project` adds up by that column, `--out hours.xlsx` saves every shift
   - `--tz Europe/Berlin` counts the real hours in the two nights when the clocks change
   - `--columns "start=Beginn, end=Ende"` when the table uses other names
3. Go through everything under "check": missing ends, overlaps, very long shifts, and with `--rest 11` too little rest.
4. Report the total in hours and minutes and as a decimal number (7:45 is 7.75, not 7.45), then overtime and extras.

To check a payslip, compare hours first and rates second, and name the first difference.

## Limits

One hour can earn several extras at once: overtime, night and weekend are added to each other, which not every contract does.
A break is taken off the normal hours and not off the night. The pay is before taxes. It does not know labor law or tariffs.
