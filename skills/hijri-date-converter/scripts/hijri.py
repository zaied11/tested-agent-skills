#!/usr/bin/env python3
"""Convert dates between the Hijri and the Gregorian calendar.

  python hijri.py 2026-12-26                    Gregorian to Hijri
  python hijri.py --hijri 1448-09-01            Hijri to Gregorian
  python hijri.py --events 1448                 important days of a Hijri year
"""
import argparse
import bisect
import sys
from datetime import date, timedelta

sys.stdout.reconfigure(encoding="utf-8")
MONTHS = [("Muharram", "محرم"), ("Safar", "صفر"), ("Rabi al-Awwal", "ربيع الأول"), ("Rabi al-Thani", "ربيع الآخر"), ("Jumada al-Ula", "جمادى الأولى"),
          ("Jumada al-Akhirah", "جمادى الآخرة"), ("Rajab", "رجب"), ("Shaban", "شعبان"), ("Ramadan", "رمضان"), ("Shawwal", "شوال"),
          ("Dhu al-Qadah", "ذو القعدة"), ("Dhu al-Hijjah", "ذو الحجة")]
DAYS = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
EVENTS = [(1, 1, "New year", "رأس السنة الهجرية"), (1, 10, "Ashura", "عاشوراء"), (3, 12, "Mawlid", "المولد النبوي"), (9, 1, "Ramadan begins", "أول رمضان"),
          (10, 1, "Eid al-Fitr", "عيد الفطر"), (12, 9, "Day of Arafah", "يوم عرفة"), (12, 10, "Eid al-Adha", "عيد الأضحى")]
# The Umm al-Qura calendar, 1365 to 1500: three hex digits a year, one bit a month, 1 for 30 days and 0 for 29.
# Taken from the table in the hijridate package (MIT license) and compared with it day by day.
FIRST_YEAR, FIRST_DAY = 1365, date(1945, 12, 5)
TABLE = (
    "aabaaaaaaaabab6aaaa5754b555ab3aa64ea95baaa555aaab4ab655aaaaab2ecab2ab6aaaabab4aab2aba2baa6b4aba5"
    "5aaab5556d2b54aea57526e936aaad555aa5b52ba95b49ba4db25d52daa5ad4aea56d4bd23d91da95b4ab5a56d2b693b"
    "49b6556a9754b6a56caad555b29b92ba95d4ada55aaab595749764baa5b52b6a56d2ae9572a75535a95d49ba4dd26d53"
    "5aaaad4b6a57527a95b4ab5536c9ae4b6a96b4ada55d25d92dc96d4ad6556d2b693749b64d72ab54b6a5752b6956b2ad"
    "94dc95d4aea56caad5556c97"
)
LENGTHS = [29 + (int(TABLE[i:i + 3], 16) >> (11 - m) & 1) for i in range(0, len(TABLE), 3) for m in range(12)]
STARTS = [FIRST_DAY]
for n in LENGTHS:
    STARTS.append(STARTS[-1] + timedelta(n))
LAST_YEAR = FIRST_YEAR + len(LENGTHS) // 12 - 1


def to_hijri(day):
    if not STARTS[0] <= day < STARTS[-1]:
        raise ValueError(f"the table covers {STARTS[0]} to {STARTS[-1] - timedelta(1)}")
    i = bisect.bisect_right(STARTS, day) - 1
    return FIRST_YEAR + i // 12, i % 12 + 1, (day - STARTS[i]).days + 1


def to_gregorian(y, m, d):
    if not FIRST_YEAR <= y <= LAST_YEAR or not 1 <= m <= 12:
        raise ValueError(f"the year must be between {FIRST_YEAR} and {LAST_YEAR}, and the month between 1 and 12")
    i = (y - FIRST_YEAR) * 12 + m - 1
    if not 1 <= d <= LENGTHS[i]:
        raise ValueError(f"{MONTHS[m - 1][0]} {y} has {LENGTHS[i]} days")
    return STARTS[i] + timedelta(d - 1)


def show(day):
    y, m, d = to_hijri(day)
    return f"{day:%A} {day} = {d} {MONTHS[m - 1][0]} {y} AH\n{DAYS[day.weekday()]} {d} {MONTHS[m - 1][1]} {y}هـ"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("dates", nargs="*", help="Gregorian dates such as 2026-12-26; empty for today")
    p.add_argument("--hijri", nargs="+", help="Hijri dates such as 1448-09-01")
    p.add_argument("--events", type=int, metavar="HIJRI_YEAR")
    a = p.parse_args()
    try:
        if a.events:
            for m, d, name, arabic in EVENTS:
                g = to_gregorian(a.events, m, d)
                print(f"{g:%a} {g} | {d} {MONTHS[m - 1][0]} | {name} | {arabic}")
        elif a.hijri:
            print("\n\n".join(show(to_gregorian(*map(int, x.replace("/", "-").split("-")))) for x in a.hijri))
        else:
            print("\n\n".join(show(date.fromisoformat(x)) for x in a.dates or [str(date.today())]))
    except (ValueError, TypeError) as e:
        sys.exit(f"error: {e}. Write dates as year-month-day")
    print("\nUmm al-Qura calendar. Where the month begins with the sighting of the moon, the date can differ by a day.")


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
