---
name: hijri-date-converter
description: "Converts dates between the Hijri and Gregorian calendars with the Umm al-Qura table (1365 to 1500 AH) and gives Ramadan, Eid and other days of a year. Use for Islamic dates, or لتحويل التاريخ الهجري والميلادي."
---

# Hijri date converter

Look the date up. Do not estimate it: Hijri months have 29 or 30 days in no simple order.

## Steps

1. Open `references/years-1445-1460.md`, which covers July 2023 to January 2039. For other years use `references/all-years.md`.
   Do not read that whole file: search it for the line of the Hijri year (`- 1375`), or for a Gregorian year and month
   (`1956-04`). If the first day you find is later than the date, the month before is the right one.
2. **Gregorian to Hijri:** find the latest first day that is not after the date. Count the days between the two and add 1.
   Example: 2026-12-26. Rajab 1448 began on 2026-12-10, which is 16 days earlier, so the date is 17 Rajab 1448.
3. **Hijri to Gregorian:** take the first day of that month and add the day minus 1.
   Example: 10 Dhu al-Hijjah 1448. The month began on 2027-05-07, plus 9 days is 2027-05-16.
4. A month ends the day before the next one begins. If someone asks for day 30 of a month with 29 days, say that this day does
   not exist.
5. Check the answer in the other direction, and check the weekday from the table.
6. Give both calendars with the weekday, in the user's language.
7. For Ramadan, Eid and Arafah always add that the date can move by a day, because many countries wait for the moon to be
   seen. For planning suggest keeping one day free on each side.

The Hijri day begins at sunset, so an evening event belongs to the next Hijri day.

## Months

| | English | Arabic | | English | Arabic |
|---|---|---|---|---|---|
| 1 | Muharram | محرم | 7 | Rajab | رجب |
| 2 | Safar | صفر | 8 | Shaban | شعبان |
| 3 | Rabi al-Awwal | ربيع الأول | 9 | Ramadan | رمضان |
| 4 | Rabi al-Thani | ربيع الآخر | 10 | Shawwal | شوال |
| 5 | Jumada al-Ula | جمادى الأولى | 11 | Dhu al-Qadah | ذو القعدة |
| 6 | Jumada al-Akhirah | جمادى الآخرة | 12 | Dhu al-Hijjah | ذو الحجة |

## Days people ask for

1 Muharram new year (رأس السنة الهجرية), 10 Muharram Ashura (عاشوراء), 12 Rabi al-Awwal Mawlid (المولد النبوي), 1 Ramadan (أول
رمضان), 1 Shawwal Eid al-Fitr (عيد الفطر), 9 Dhu al-Hijjah Arafah (يوم عرفة), 10 Dhu al-Hijjah Eid al-Adha (عيد الأضحى).

## Limits

Saudi Arabia uses this calendar for civil dates; other countries can differ by a day or two. Do not decide a religious
question from this result; point to the local authority.
