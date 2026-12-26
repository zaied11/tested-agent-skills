#!/usr/bin/env python3
"""Rebuild the tables and examples of the text edition in directory/ from the programs in plugins/.

The Claude directory takes text, not programs, from people it has not verified. So the programs stay in plugins/, and
what they know goes into tables here. Run it after changing a program: python make_tables.py
"""
import importlib.util
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AMOUNTS = [(code, amount) for code, amounts in {
    "IQD": "1 2 3 10 11 12 19 20 21 28 99 100 101 102 103 110 111 150 200 201 250 300 999 1000 1001 1002 1100 2000 2500 3000 10000 11000 14000 14500 "
           "20000 25500 100000 101000 102000 200000 250000 1000000 1250000 2000000 3000005 11500000 200000000 1000000000 1250.5 0.75",
    "TRY": "1 2 3 8 10 11 12 21 28 101 102 200 1000", "SAR": "99.95 0.08 1.01 2.02 11.11 1000.5", "EGP": "18 1000", "USD": "3.01 12 1500.25", "EUR": "1 2 3.75 102", "GBP": "1.01 30.5",
}.items() for amount in amounts.split()]


def load(skill, script):
    spec = importlib.util.spec_from_file_location(script, ROOT / "plugins/arabic/skills" / skill / "scripts" / f"{script}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def row(*cells):
    return "| " + " | ".join(map(str, cells)) + " |"


def table(head, rows):
    return "\n".join([row(*head), "|" + "---|" * len(head), *(row(*r) for r in rows)])


def tables():
    """{file: text} for every generated file."""
    m, h, out = load("amount-in-words", "amount_words"), load("hijri-date-converter", "hijri"), {}
    folder = "directory/arabic/skills/amount-in-words/references/"
    out[folder + "currencies.md"] = "# Currencies\n\n" + table(
        ("Code", "1, and after 00", "2", "3 to 10", "11 to 99", "Gender", "Small unit"),
        [(code, *m.forms(c[0], c[1])[:4], "feminine" if m.NOUNS[c[0]][4] else "masculine", f"{10 ** c[3]} {c[2]}") for code, c in m.MONEY.items()]
    ) + "\n\n## Small units\n\n" + table(("1, and after 00", "2", "3 to 10", "11 to 99", "Gender"),
                                          [(*m.NOUNS[u][:4], "feminine" if m.NOUNS[u][4] else "masculine") for u in dict.fromkeys(c[2] for c in m.MONEY.values())]
    ) + "\n\n## In English\n\n" + table(("Code", "One", "More", "Small unit: one", "Small unit: more"), [(code, *c[4:]) for code, c in m.MONEY.items()]) + "\n"
    out[folder + "examples.md"] = "# Checked examples\n\nEvery line was written by a program and read back into digits.\n\n" + table(
        ("Amount", "Arabic", "English"), [(f"{amount} {code}", m.write(Decimal(amount), code, "ar"), m.write(Decimal(amount), code, "en")) for code, amount in AMOUNTS]) + "\n"
    folder = "directory/arabic/skills/hijri-date-converter/references/"
    first = lambda y, month: h.to_gregorian(y, month, 1)
    names = [english for english, _ in h.MONTHS]
    out[folder + "years-1445-1460.md"] = ("# First day of each Hijri month, 1445 to 1460\n\nUmm al-Qura calendar, July 2023 to January 2039. Each cell is the Gregorian date and the weekday.\n\n"
                                          + table(("Year", *names), [(y, *(f"{first(y, k):%Y-%m-%d %a}" for k in range(1, 13))) for y in range(1445, 1461)]) + "\n")
    out[folder + "all-years.md"] = (f"# First day of each Hijri month, {h.FIRST_YEAR} to {h.LAST_YEAR}\n\nUmm al-Qura calendar. A line holds the year and the first days of its twelve months, from Muharram to "
                                    f"Dhu al-Hijjah. The table ends on {h.STARTS[-1] - timedelta(1)}. Search for the line that starts with the year.\n\n"
                                    + "\n".join(f"- {y}: " + " ".join(str(first(y, k)) for k in range(1, 13)) for y in range(h.FIRST_YEAR, h.LAST_YEAR + 1)) + "\n")
    return out


if __name__ == "__main__":
    for name, text in tables().items():
        (ROOT / name).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / name).write_text(text, encoding="utf-8")
