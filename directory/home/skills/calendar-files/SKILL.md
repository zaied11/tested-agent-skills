---
name: calendar-files
description: "Turns a timetable, a course plan or a list of dates into the text of a calendar file (.ics) that phones and computers can open: repeats, exceptions, reminders, whole days, two time zones. Use when dates have to get into a calendar."
---

# Calendar files

A calendar file is plain text. One wrong line, and the phone refuses the whole file or shows the event an hour off.

## Steps

1. Make a table first: title, weekday, date, start, end, place, repeat, reminder. Ask what is missing. If a date such as 03/04/2027 can be read in two ways, ask
   which number is the month.
2. Read the table back with the weekday of every date. A wrong date shows at once.
3. Choose the form of the times:
   - everybody in the same time zone, or an event that repeats: `20270406T183000`, without a letter at the end. It is that hour on the clock, summer and winter
   - one event for people in several time zones: turn it into UTC and end it with `Z`, such as `20270406T163000Z`
   - a whole day: `DTSTART;VALUE=DATE:20270416` and `DTEND;VALUE=DATE:20270417`. The end is the day **after** the last day
4. Write the file as in the example. Every event needs a `UID` that exists only once and a `DTSTAMP`, the time when the file is made, in UTC.
5. Take the line for a repeat from the table. It ends with `;COUNT=10` for ten dates or `;UNTIL=20270629T235959` for a last day. Days without it stand in
   `EXDATE`, in the same form as `DTSTART`.
6. In titles, places and notes put `\` in front of a comma, a semicolon and a `\`, and write `\n` for a new line.
7. Keep lines short. A line of more than 75 bytes goes on in the next line, which then begins with one space. A letter outside A to Z needs 2 to 4 bytes.
8. Check: every `BEGIN` has its `END`, every end is later than its start, `DTSTART` is itself a day of the repeat, no `UID` stands there twice.
9. Give the text to the user as a file with the ending `.ics`. On a phone it is opened with a tap, on a computer with Import in the settings of the calendar.

## Repeats

Starting on Tuesday, 5 January 2027:

| Repeat | Line | The first four dates |
|---|---|---|
| every day | `RRULE:FREQ=DAILY` | 5, 6, 7, 8 January |
| Monday to Friday | `RRULE:FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR` | 5, 6, 7, 8 January |
| every week | `RRULE:FREQ=WEEKLY` | 5, 12, 19, 26 January |
| Tuesday and Thursday | `RRULE:FREQ=WEEKLY;BYDAY=TU,TH` | 5, 7, 12, 14 January |
| every second week | `RRULE:FREQ=WEEKLY;INTERVAL=2` | 5, 19 January, 2, 16 February |
| every month on the 5th | `RRULE:FREQ=MONTHLY` | 5 January, 5 February, 5 March, 5 April |
| first Tuesday of the month | `RRULE:FREQ=MONTHLY;BYDAY=1TU` | 5 January, 2 February, 2 March, 6 April |
| every year | `RRULE:FREQ=YEARLY` | 5 January of 2027, 2028, 2029, 2030 |

The last day of each month is `RRULE:FREQ=MONTHLY;BYMONTHDAY=-1`, and `DTSTART` has to be a last day. An event on the 31st that repeats monthly leaves out the months
without a 31st.

## Example

Spanish course on Tuesdays from 18:30 to 20:00, ten times from 6 April 2027, not on 1 June, reminder one hour before. Exam on Friday, 16 July, the whole day.

```
BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//Home//Timetable//EN
BEGIN:VEVENT
UID:spanish-2027-04-06@timetable
DTSTAMP:20270102T090000Z
DTSTART:20270406T183000
DTEND:20270406T200000
RRULE:FREQ=WEEKLY;COUNT=11
EXDATE:20270601T183000
SUMMARY:Spanish course
LOCATION:Room 4\, Station Road 12
BEGIN:VALARM
ACTION:DISPLAY
DESCRIPTION:Spanish course
TRIGGER:-PT1H
END:VALARM
END:VEVENT
BEGIN:VEVENT
UID:spanish-exam@timetable
DTSTAMP:20270102T090000Z
DTSTART;VALUE=DATE:20270716
DTEND;VALUE=DATE:20270717
SUMMARY:Spanish exam
END:VEVENT
END:VCALENDAR
```

`COUNT` is 11 and not 10: the free day of 1 June counts too. The last lesson is on 15 June. Reminders: `-PT30M` is 30 minutes before, `-P1D` a day before.

## Limits

Opening the same file twice can make doubles in some calendars. Nobody is invited by such a file. All dates are those of the common (Gregorian) calendar.
