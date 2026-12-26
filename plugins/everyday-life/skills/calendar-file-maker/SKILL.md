---
name: calendar-file-maker
description: "Turns a list of events into a calendar file (.ics) for Google, Apple or Outlook, with any time zone, repeats and reminders that survive clock changes. Use for schedules, timetables, shifts, courses or trips."
---

# Calendar file maker

`scripts/make_ics.py` writes a standard calendar file from a table. Python 3.9+, no packages (Windows: `pip install tzdata`).

## Steps

1. Take the user's own table (Excel, OpenDocument or CSV), or write one with a row for each event. Only `title` and `start`
   are required. Titles and notes can be in any language.
   - `start`: `2027-01-05 18:30`, or only the date for a whole day. `end`: a date, a time or both; or `duration`: `90`,
     `1:30`, `2h`. Two columns `date` and `time` work too.
   - `repeat`: `daily`, `weekdays`, `weekly`, `weekly/2` (every second week), `weekly:TU,TH`, `monthly`, `monthly:2TU`
     (second Tuesday), `monthly:last`, `yearly`. Stop it with `until` (a date) or `times` (10 lessons). `skip` holds the
     dates without it, such as holidays; ten lessons stay ten.
   - `tz` and `end_tz`: other time zones for one event, such as a flight that lands in another one.
   - `location`, `notes`, `url`, `remind` (`30`, `2h`, `1d` before).
2. Ask for the city when the time zone is not certain, then run
   `python scripts/make_ics.py events.csv --tz America/Sao_Paulo -o events.ics` with the zone of that city.
   - `--columns "title=Titel, start=Beginn"` when the table uses other names
   - `--skip "2027-02-16; 2027-03-02"` for days on which nothing that repeats takes place
3. If it says that a date can be read in two ways, ask the user which number is the month and add `--day-first` or
   `--month-first`. Read the printed list back to the user: the weekday shows a wrong date at once. If it warns about old
   time zone data, do what it says and make the file again.
4. Tell them how to open it: tap the file on a phone, or use Import in the calendar's settings on a computer.

## Limits

Importing the same file twice can create doubles in some calendars. It does not invite people. An event on the 31st that
repeats `monthly` skips the shorter months; the script warns about it. Dates in the file are those of the common
(Gregorian) calendar.
