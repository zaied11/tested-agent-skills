---
name: time-zones
description: "Gives the right time in two or more places of the world, with the clock changes of 2027 and 2028 and the rules that are new since 2025. Use to convert a time, plan a call across borders or check a time difference."
---

# Time zones

Take every offset from the tables here, not from memory. Since 2025 Morocco, Cuba and large parts of Canada have new rules,
and each country changes its clocks on days of its own.

The tables hold from 26 December 2026 to 31 December 2028.

## Steps

1. Find both places in `references/time-zones.md`. Search for the name; do not read the whole file. For a place that is
   not there take its country. The states of the United States and Australia and the provinces of Canada are listed too;
   in other countries with several times ask for the nearest big city. Some names exist twice, such as Birmingham,
   Valencia or San Jose: say which one you took.
2. Does the line say "all year"? Then that is the offset. If it gives one offset for January and one for July, open
   `references/clock-changes.md`, find the rule that the line names, and see which of the two holds on that day. On the day
   of a change one hour is missing or comes twice: if the time falls into it, say so.
3. UTC = local time minus its offset. Time in the other place = UTC plus its offset. Taking away a negative offset means
   adding it.
4. A result below 00:00 belongs to the day before, a result from 24:00 on to the day after.
5. Answer with weekday, date and time for every place, and add the offset, such as UTC+05:30.
6. For a meeting that repeats, look at the changes of both places between the first and the last date, and name the first
   meeting at which one side has to come at another hour.

## Examples

**The same day.** Thursday, 18 March 2027, 16:00 in Casablanca. What time is it in Toronto?

- Casablanca: +00:00 all year, so it is 16:00 UTC.
- Toronto: rule North America, and the July offset -04:00 holds from 14 March 2027.
- 16:00 - 4:00 = 12:00 on the same Thursday.

**The next day.** Monday, 5 April 2027, 09:00 in Los Angeles. What time is it in Auckland?

- Los Angeles: rule North America, -07:00 since 14 March. 09:00 + 7:00 = 16:00 UTC.
- Auckland: rule New Zealand, and the July offset +12:00 holds from 4 April.
- 16:00 + 12:00 = 28:00, which is 04:00 on Tuesday, 6 April 2027.

## Limits

The tables come from the time zone database 2026f. A government can change the clocks at a few weeks' notice, so for a
flight, an exam or a hearing compare with the ticket or the letter. For other years the tables do not hold: say so.
