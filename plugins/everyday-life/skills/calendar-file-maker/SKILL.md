---
name: calendar-file-maker
description: "Turns a list of events into a calendar file (.ics) for Google, Apple or Outlook, with any time zone, repeats and reminders that survive clock changes. Use for schedules, timetables, shifts, courses or trips."
---

# Calendar file maker

`scripts/make_ics.py` writes a standard calendar file from a CSV. Python 3.9+, no packages (Windows: `pip install tzdata`).

## Steps

1. Collect the events in a CSV with the columns `title, start, end, duration, location, notes, repeat, until, remind`.
   Only `title` and `start` are required. Titles and notes can be in any language.
   - `start`: `2027-01-05 18:30`, or `2027-01-05` for a whole day. Always write the year, and turn dates such as 05/01
     into this form yourself after asking which number is the month.
   - `duration`: minutes, used when `end` is empty. Without both, an event lasts 60 minutes.
   - `repeat`: `daily`, `weekly`, `monthly`, `yearly`; `weekly/2` for every second week; `weekly:TU,TH` for certain days.
   - `remind`: minutes before the start.
2. Ask for the city when the time zone is not certain, then run
   `python scripts/make_ics.py events.csv --tz America/Sao_Paulo -o events.ics` with the zone of that city.
3. Read the printed list back to the user. The weekday in it is the quickest way to notice a wrong date. If it warns about old
   time zone data, do what it says and make the file again.
4. Tell them how to open it: tap the file on a phone, or use Import in the calendar's settings on a computer.

## Limits

Importing the same file twice can create doubles in some calendars. It does not invite people. An event on the 31st that
repeats monthly skips the shorter months; the script warns about it. Dates are those of the common (Gregorian) calendar.
