---
name: cron-lines
description: "Reads a cron line, works out its next times by hand and names the traps: two day fields joined by OR, steps that do not divide the hour, clock changes. Use to write or check a schedule for a server, a backup or a workflow."
---

# Cron lines

A cron line has five fields and is misread all the time. Work out the next times one by one and read them to the user in their own time zone: that finds more
mistakes than any explanation.

## The five fields

| Field | Values | Names |
|---|---|---|
| 1. minute | 0 to 59 | |
| 2. hour | 0 to 23 | |
| 3. day of the month | 1 to 31 | |
| 4. month | 1 to 12 | jan to dec |
| 5. weekday | 0 to 7; 0 and 7 are both Sunday | sun to sat |

| Written | Means | Example |
|---|---|---|
| `*` | every value | |
| `a,b` | each of these | `0,30`: 0 and 30 |
| `a-b` | from a to b, both included | `1-5`: 1, 2, 3, 4 and 5 |
| `*/n` | the lowest value of the field, then every n-th | `*/20` for minutes: 0, 20 and 40 |
| `a-b/n` | from a in steps of n, not beyond b | `9-17/4` for hours: 9, 13 and 17 |
| `a/n` | from a in steps of n to the end of the field | `5/20` for minutes: 5, 25 and 45 |

`@hourly` is `0 * * * *`, `@daily` is `0 0 * * *`, `@weekly` is `0 0 * * 0`, `@monthly` is `0 0 1 * *` and `@yearly` is `0 0 1 1 *`.

## Steps

1. Count the fields. Six or seven fields, or the signs `?`, `L`, `W` and `#`, belong to Quartz or AWS. Other rules hold there, for example 1 is Sunday. Say so
   and do not read such a line with this page.
2. Write out the values of each field.
3. Look at the two day fields, 3 and 5. If only one of them is set, that one decides. If both are set, the job starts on every day on which **one or the
   other** fits. If one of the two is a step such as `*/2`, programs differ: propose a line without it.
4. Ask for the time zone of the server. If nobody knows it, take UTC, which most servers, GitHub Actions and Kubernetes use, and say that you did.
5. Write down the next five times with weekday and date, in the zone of the server and in the zone of the user.
6. Go through the traps.
7. For a new line ask first which days are working days: Monday to Friday is `1-5`, Sunday to Thursday is `0-4`. Then show the five times and ask whether this
   is what was meant.

## Traps

| The line | What happens | Better |
|---|---|---|
| `0 9 13 * 5` | 9:00 on every 13th and on every Friday, not on Friday the 13th | set one day field and let the job look at the other |
| `*/7 * * * *` | the count starts again every hour: 49, 56, then 0, a gap of 4 minutes | a step that divides 60: 1, 2, 3, 4, 5, 6, 10, 12, 15, 20 or 30 |
| `0 */5 * * *` | 15:00, 20:00, then 0:00, a gap of 4 hours | a step that divides 24: 1, 2, 3, 4, 6, 8 or 12 |
| `* 3 * * *` | 60 times between 3:00 and 3:59 | `0 3 * * *` |
| `0 0 31 * *` | only in the seven months that have a 31st | the 1st of the next month |
| `0 0 30 2 *` | never | |
| `0 0 * * 0` | at midnight when Sunday begins, not when it ends | `0 0 * * 1` for the end of Sunday |
| a time between 0:00 and 4:00 in a zone that changes its clocks | missed on one day of the year and doubled on another | another hour, or UTC |

The last gap of a step is the rest of the division: 60 divided by 7 leaves 4.

## Examples

**The first Monday of the month?** The line is `30 6 1-7 * 1`. Fields 3 and 5 are both set, so either is enough. January 2027 has its Mondays on 4, 11, 18
and 25. The job starts on the days 1 to 7 and also on 11, 18 and 25: ten times instead of once. Better: `30 6 1-7 * *`, and the job itself stops when the day
is not a Monday.

**Office hours.** The line is `0 9-17/4 * * 1-5`, the server uses UTC, the user lives in Karachi, five hours ahead. After Friday, 1 January 2027, 10:00 UTC:

| Server, UTC | Karachi |
|---|---|
| Friday 1 January, 13:00 | 18:00 |
| Friday 1 January, 17:00 | 22:00 |
| Monday 4 January, 09:00 | 14:00 |
| Monday 4 January, 13:00 | 18:00 |
| Monday 4 January, 17:00 | 22:00 |

Answer: "Three times on every working day, for you at 14:00, 18:00 and 22:00. Did you mean office hours in Karachi? Then the hours in the line are 4, 8 and 12."

## Limits

This is standard cron with five fields, as on Linux. The line does not say how long a job takes: ask, because the next start can come before the last one has
ended.
