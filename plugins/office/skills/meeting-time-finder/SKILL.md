---
name: meeting-time-finder
description: "Finds meeting times that suit people in different cities and time zones, with their own working hours and weekends, and warns about clock changes nearby. Use for international calls, interviews, families or online classes."
---

# Meeting time finder

`scripts/find_time.py` compares everyone's working hours on a given date. Python 3.9+, no packages (on Windows,
`pip install tzdata`).

## Steps

1. Ask for each person's city, their usual hours if not 9 to 17, and their weekend if not Saturday and Sunday.
2. Run, for example:
   `python scripts/find_time.py --date 2027-03-24 --minutes 45 "Ana=Sao Paulo" "Ravi=Mumbai:10-19:sun" "Amira=Dubai" "Sam=New York:8-16"`
   Each person is name=city, then the hours, then the days off. Leave out what is usual.
3. Check the line that shows which time zone was taken for each city. If it warns that the time zone data is old, do first what
   it says: Morocco, Cuba and large parts of Canada have new clock rules since 2026.
4. Offer two or three options and write each person's own local time, not just one zone.
5. When nothing fits, the script lists the least uncomfortable times and who has to stretch. For a regular meeting suggest
   taking turns.
6. Mention a clock change if the script warns about one: a weekly meeting then moves for some of the people.

It knows about 690 cities and countries by their English names, and every zone name such as `Asia/Kolkata`. For another
place give the largest city nearby. Countries with several time zones need a city.

## Limits

It knows hours and weekends, not calendars or public holidays. Ask about holidays when the date is near one.
