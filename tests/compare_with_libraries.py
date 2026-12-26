"""Compare the scripts with well-known libraries on random cases. Not needed for normal use.

  pip install numpy scipy numpy-financial pillow icalendar recurring-ical-events openpyxl tzdata croniter schwifty hijridate statsmodels wcag-contrast-ratio num2words
  python tests/compare_with_libraries.py
"""
import csv
import io
import random
import subprocess
import sys
import tempfile
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).parent))
from conftest import SKILLS  # noqa: E402
from test_everyday import load  # noqa: E402

R = random.Random(2026)


def loans():
    import numpy_financial as nf
    m, bad = load("loan-planner/scripts/loan.py"), 0
    for _ in range(500):
        amount, rate, months = R.randint(500, 90000), R.choice([1.5, 3, 4.75, 7.9, 12, 19.99]), R.randint(2, 360)
        each = m.level_payment(Decimal(amount), Decimal(str(rate)) / 1200, months)
        cent = Decimal("0.01")
        rows = m.schedule(Decimal(amount), Decimal(str(rate)) / 1200, each.quantize(cent), Decimal(0), cent, months)
        ok = abs(float(each) + nf.pmt(rate / 1200, months, amount)) < 1e-6 and len(rows) == months and rows[-1][4] == 0
        pays = [float(r[1]) for r in rows]
        bad += not (ok and abs(float(m.true_rate(Decimal(amount - 50), [r[1] for r in rows])) - nf.irr([50 - amount] + pays)) < 1e-7)
    return "loan-planner", "numpy-financial", 500, "loans", bad


def ibans():
    from schwifty import IBAN
    m, bad, n = load("iban-check/scripts/iban.py"), 0, 0
    countries = [c for c, r in m.RULES.items() if not r[2]]
    while n < 3000:
        try:
            good = str(IBAN.random(country_code=R.choice(countries)))
        except Exception:
            continue
        i = R.randrange(2, len(good))
        for text in (good, good[:i] + R.choice("0123456789ABCXYZ") + good[i + 1:], good[:i] + good[i + 1:]):
            bad += (m.check(text)[1] == "") != IBAN(text, allow_invalid=True).is_valid
            n += 1
    return "iban-check", "schwifty", n, "numbers, right and damaged", bad


def crons():
    from croniter import croniter
    m, bad, n = load("cron-explainer/scripts/cron.py"), 0, 0

    def part(low, high, star):
        x = R.random()
        if x < star:
            return "*"
        if x < star + .15:
            return f"*/{R.randint(2, min(12, high))}"
        if x < star + .3:
            a = R.randint(low, high - 1)
            return f"{a}-{R.randint(a + 1, high)}"
        return ",".join(map(str, sorted({R.randint(low, high) for _ in range(R.randint(1, 3))})))
    while n < 2000:
        e = [part(0, 59, .4), part(0, 23, .4), part(1, 28, .6), part(1, 12, .7), part(0, 6, .6)]
        if e[2].startswith("*/") or e[4].startswith("*/"):
            continue  # Unix systems disagree about these with croniter
        start = datetime(2027, R.randint(1, 12), R.randint(1, 28), R.randint(0, 23), R.randint(0, 59), tzinfo=timezone.utc)
        it = croniter(" ".join(e), start)
        mine, _ = m.runs(e, [m.field(x, *k) for x, k in zip(e, m.FIELDS)], start, timezone.utc, 4)
        bad += mine != [it.get_next(datetime) for _ in range(4)]
        n += 1
    return "cron-explainer", "croniter", n, "schedules, 4 runs each", bad


def hijri():
    from hijridate import Gregorian
    m, bad, n = load("hijri-date-converter/scripts/hijri.py"), 0, 0
    day = m.STARTS[0]
    while day < m.STARTS[-1]:
        want = Gregorian(day.year, day.month, day.day).to_hijri().datetuple()
        bad += m.to_hijri(day) != want or m.to_gregorian(*want) != day
        day += timedelta(1)
        n += 1
    return "hijri-date-converter", "hijridate", n, "days, both directions", bad


def ab_tests():
    from statsmodels.stats.proportion import confint_proportions_2indep
    m, bad = load("ab-test-judge/scripts/ab_test.py"), 0
    for _ in range(1000):
        n1, n2 = R.randint(20, 9000), R.randint(20, 9000)
        k1, k2 = (R.randint(1, max(2, int(n * R.random() * .5))) for n in (n1, n2))
        want = confint_proportions_2indep(k2, n2, k1, n1, method="newcomb", compare="diff")
        bad += max(abs(a - b) for a, b in zip(m.difference(k1, n1, k2, n2, 95), want)) > 1e-12
    return "ab-test-judge", "statsmodels", 1000, "tests", bad


def pilots():
    from scipy.stats import beta
    m, bad = load("pilot-size-planner/scripts/pilot_size.py"), 0
    for _ in range(1500):
        people = R.randint(1, 400)
        good = R.randint(0, people)
        bad += abs(m.proven_rate(good, people) - (beta.ppf(0.05, good, people - good + 1) if good else 0)) > 1e-6
    return "pilot-size-planner", "scipy", 1500, "test results", bad


def workdays():
    import numpy as np
    script, bad = SKILLS["workday-calculator"] / "scripts/workdays.py", 0
    names = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
    for _ in range(150):
        a, off = date(2026, 1, 1) + timedelta(R.randrange(900)), R.sample(range(7), R.randint(1, 3))
        b, n = a + timedelta(R.randrange(200)), R.randint(1, 40)
        free = [a + timedelta(R.randrange(-30, 200)) for _ in range(R.randint(1, 9))]
        rules = {"weekmask": "".join("0" if i in off else "1" for i in range(7)), "holidays": free}
        ask = lambda *args: subprocess.run([sys.executable, str(script), *map(str, args), "--weekend", ",".join(names[i] for i in off), "--holidays", ",".join(map(str, free))],
                                           capture_output=True, text=True, encoding="utf-8").stdout.split()
        bad += int(ask("between", a, b)[0]) != np.busday_count(a, b + timedelta(1), **rules)
        bad += ask("add", a, n)[1] != str(np.busday_offset(np.busday_offset(a, 0, roll="backward", **rules), n, **rules))
    return "workday-calculator", "numpy", 300, "deadlines", bad


def contrast():
    import wcag_contrast_ratio as w
    m, bad = load("color-contrast-fixer/scripts/contrast.py"), 0
    for _ in range(5000):
        a, b = (tuple(R.randrange(256) for _ in range(3)) for _ in range(2))
        bad += abs(m.ratio(a, b) - w.rgb([x / 255 for x in a], [x / 255 for x in b])) > 1e-3
    return "color-contrast-fixer", "wcag-contrast-ratio", 5000, "color pairs", bad


def words():
    from num2words import num2words
    m, bad = load("amount-in-words/scripts/amount_words.py"), 0
    for _ in range(5000):
        n = R.randrange(10 ** R.randint(1, 15))
        bad += m.english(n) != num2words(n).replace(",", "").replace(" and ", " ")
    return "amount-in-words (English)", "num2words", 5000, "amounts", bad


def photos():
    from PIL import Image, ImageOps
    clean, size = load("photo-privacy-cleaner/scripts/clean_photo.py"), load("print-size-check/scripts/print_size.py")
    bad = n = 0
    with tempfile.TemporaryDirectory() as folder:
        for turn in range(1, 9):
            for kind in ("JPEG", "PNG", "WEBP"):
                for mode in ("RGB", "L"):
                    w, h = R.randint(5, 90), R.randint(5, 90)
                    im = Image.frombytes(mode, (w, h), R.randbytes(w * h * len(mode)))
                    exif = Image.Exif()
                    exif[0x0112], exif[0x010F], exif[0x0110] = turn, "SecretMaker", "SecretPhone"
                    exif.get_ifd(0x8825).update({1: "N", 2: (33.0, 18.0, 0.0), 3: "E", 4: (44.0, 21.0, 0.0)})
                    b = io.BytesIO()
                    im.save(b, kind, exif=exif)
                    new, found = clean.clean(b.getvalue())
                    before, after = Image.open(b), Image.open(io.BytesIO(new))
                    same = ImageOps.exif_transpose(before).tobytes() == ImageOps.exif_transpose(after).tobytes()
                    bad += not (same and found and b"Secret" not in new and not after.getexif().get_ifd(0x8825))
                    file = Path(folder) / f"a.{kind}"
                    file.write_bytes(b.getvalue())
                    if kind == "JPEG":
                        bad += tuple(size.pixels(file)) != ImageOps.exif_transpose(before).size
                    n += 1
    return "photo-privacy-cleaner, print-size-check", "Pillow", n, "photos, same pixels and nothing left", bad


def calendars():
    import recurring_ical_events
    from icalendar import Calendar
    bad = n = 0
    with tempfile.TemporaryDirectory() as folder:
        for zone in ("Asia/Baghdad", "Europe/Berlin", "America/New_York", "Asia/Kolkata", "Australia/Sydney", "Africa/Cairo", "Europe/London", "UTC"):
            tz, source, target = ZoneInfo(zone), Path(folder) / "e.csv", Path(folder) / "e.ics"
            rows, want = [["title", "start", "duration", "repeat", "until"]], set()
            for i in range(12):
                first = datetime(2027, R.randint(1, 10), R.randint(1, 28), R.randint(6, 22), R.choice([0, 15, 30]))
                minutes, weeks = R.choice([30, 45, 90]), R.randint(0, 20)
                until = first.date() + timedelta(7 * weeks)
                rows.append([f"Event {i}", f"{first:%Y-%m-%d %H:%M}", minutes, "weekly" if weeks else "", until if weeks else ""])
                want |= {(f"Event {i}", (first + timedelta(7 * k)).replace(tzinfo=tz).astimezone(timezone.utc), minutes) for k in range(weeks + 1)}
            with open(source, "w", newline="") as f:
                csv.writer(f).writerows(rows)
            subprocess.run([sys.executable, str(SKILLS["calendar-file-maker"] / "scripts/make_ics.py"), str(source), "--tz", zone, "-o", str(target)], check=True, capture_output=True)
            seen = recurring_ical_events.of(Calendar.from_ical(target.read_bytes())).between(date(2027, 1, 1), date(2028, 6, 1))
            got = {(str(e["SUMMARY"]), e["DTSTART"].dt.astimezone(timezone.utc), int((e["DTEND"].dt - e["DTSTART"].dt).total_seconds() // 60)) for e in seen}
            bad += len(want ^ got)
            n += len(want)
    return "calendar-file-maker", "icalendar", n, "appointments in 8 time zones", bad


def excel():
    """Workbooks written by openpyxl and read by shared/files.py, and the other way round."""
    import openpyxl
    from conftest import load as shared
    files, rng, n, bad = shared("shared/files.py"), random.Random(11), 0, 0
    with tempfile.TemporaryDirectory() as folder:
        for k in range(12):
            rows = []
            for _ in range(80):
                rows.append([rng.choice((None, "Zoë 漢字 شاي", "007", "a\nb", True, rng.randrange(-10 ** 9, 10 ** 9), rng.randrange(1, 10 ** 7) / 1000, date(1901, 3, 1) + timedelta(rng.randrange(70000)), datetime(2026, 1, 1) + timedelta(minutes=rng.randrange(10 ** 6)))) for _ in range(12)])
            book = openpyxl.Workbook()
            for r in rows:
                book.active.append(r)
            book.save(f"{folder}/{k}.xlsx")
            got = {line: cells for line, cells in files.rows(f"{folder}/{k}.xlsx")}
            for y, r in enumerate(rows, 1):
                for x, v in enumerate(r):
                    want = "" if v is None else str(v).upper() if v is True else files.plain(repr(v)) if isinstance(v, (int, float)) else (f"{v:%Y-%m-%d %H:%M}".replace(" 00:00", "") if isinstance(v, datetime) else str(v))
                    n, bad = n + 1, bad + (([*got.get(y, []), *[""] * 12][x]) != want)
            files.save(f"{folder}/w.xlsx", [[f"c{i}" for i in range(12)], *[["" if v is True else v for v in r] for r in rows]])
            for r, there in zip(rows, openpyxl.load_workbook(f"{folder}/w.xlsx").active.iter_rows(min_row=2, max_col=12, values_only=True)):
                for v, w in zip(r, there):
                    same = w is None if v in (None, True) else w.date() == v if type(v) is date else abs((w - v).total_seconds()) < 1 if isinstance(v, datetime) else w == v if isinstance(v, (str, int)) else abs(w - v) < 1e-9
                    n, bad = n + 1, bad + (not same)
    return "Excel files", "openpyxl", n, "cells, read and written", bad


if __name__ == "__main__":
    failed = 0
    for job in (loans, ibans, crons, hijri, workdays, ab_tests, pilots, contrast, words, photos, calendars, excel):
        skill, library, n, what, bad = job()
        failed += bad
        print(f"{skill:40} {library:20} {n:7,} {what:38} different: {bad}", flush=True)
    sys.exit(1 if failed else 0)
