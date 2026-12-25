---
name: meeting-time-finder
description: "Finds meeting times that suit people in different time zones, with their own hours and weekends, and warns about clock changes nearby. Use for international calls, or لاختيار وقت اجتماع بين عدة دول."
---

# Meeting time finder

`scripts/find_time.py` compares everyone's working hours on a given date. Python 3.9+, no packages (on Windows,
`pip install tzdata`).

## Steps

1. Ask for each person's city, their usual hours if not 9 to 17, and their weekend if not Saturday and Sunday.
2. Run, for example:
   `python scripts/find_time.py --date 2027-03-24 --minutes 45 "Ali=Baghdad:9-17:fri,sat" "Eva=Berlin" "Sam=New York:8-16"`
3. Offer two or three options and write each person's own local time, not just one zone.
4. When nothing fits, the script lists the least uncomfortable times and who has to stretch. For a regular meeting suggest
   taking turns.
5. Mention a clock change if the script warns about one: a weekly meeting then moves for some of the people.

City names work when the time zone database has them; otherwise use the zone name, such as `Asia/Riyadh`.

## Limits

It knows hours and weekends, not calendars or public holidays. Ask about holidays when the date is near one.
