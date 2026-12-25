---
name: hijri-date-converter
description: "Converts dates between the Hijri and Gregorian calendars with the Umm al-Qura table (1365 to 1500 AH) and lists Ramadan, Eid and other days of a year. Use for Islamic dates, or لتحويل التاريخ الهجري والميلادي."
---

# Hijri date converter

`scripts/hijri.py` looks dates up in the Umm al-Qura table instead of estimating them. Python 3.9+, no packages.

## Steps

1. Run one of these:
   - `python scripts/hijri.py 2026-12-26` for Gregorian to Hijri; without a date it converts today
   - `python scripts/hijri.py --hijri 1448-09-01` for Hijri to Gregorian
   - `python scripts/hijri.py --events 1448` for the important days of a Hijri year
2. Give both calendars with the weekday, in the user's language. The output has an Arabic line ready.
3. For Ramadan, Eid and Arafah always add that the date can move by a day, because many countries wait for the moon to be
   seen. For planning suggest keeping one day free on each side.

The Hijri day begins at sunset, so an evening event belongs to the next Hijri day.

## Limits

The table covers 1945-12-05 to 2077-11-16. Saudi Arabia uses it for its civil calendar; other countries can differ by a day
or two. Do not decide a religious question from this result; point to the local authority.
