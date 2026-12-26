#!/usr/bin/env python3
"""Loan payments, total interest and the true yearly rate.

  python loan.py --amount 10000 --rate 8 --months 36
  python loan.py --amount 10000 --rate 6 --months 36 --flat --fee 150
  python loan.py --amount 10000 --rate 8 --months 36 --extra 50 --schedule
  python loan.py --payment 300 --rate 8 --months 36                                    how much can I borrow for 300 a month?
  python loan.py --payment 300 --rate 8 --amount 10000 --out plan.xlsx --start 2027-02-01      how long does it take? With the plan as a table
"""
import argparse
import calendar
import sys
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_DOWN, ROUND_HALF_UP, getcontext
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from files import save

getcontext().prec = 40


def number(text):
    """7.5 and 7,5 are the same; 1,200 is refused, because it means 1.2 in one country and 1200 in the next."""
    try:
        t = text.replace(" ", "")
        if t.count(",") == 1 and "." not in t and len(t) - t.index(",") != 4:
            t = t.replace(",", ".")
        return Decimal(t)
    except InvalidOperation:
        raise argparse.ArgumentTypeError(f"write {text!r} without a sign between the thousands, such as 10000 or 7.5")


def level_payment(amount, monthly, months):
    if not monthly:
        return amount / months
    growth = (1 + monthly) ** months
    return amount * monthly * growth / (growth - 1)


def schedule(amount, monthly, payment, extra, cent, months):
    """Rows of (month, payment, interest, principal, balance). The last payment clears the rounding."""
    balance, out = amount, []
    while balance > 0:
        interest = (balance * monthly).quantize(cent, ROUND_HALF_UP)
        pay = balance + interest if len(out) + 1 == months else min(payment + extra, balance + interest)
        if pay <= interest:
            sys.exit("error: the payment does not even cover the interest")
        balance += interest - pay
        out.append((len(out) + 1, pay, interest, pay - interest, balance))
    return out


def true_rate(received, payments):
    """The monthly rate at which the payments are worth what was received."""
    worth = lambda r: sum(p / (1 + r) ** k for k, p in enumerate(payments, 1))
    low, high = Decimal(0), Decimal(1)
    if worth(low) <= received:
        return low
    for _ in range(100):
        mid = (low + high) / 2
        low, high = (mid, high) if worth(mid) > received else (low, mid)
    return low


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--amount", type=number)
    p.add_argument("--rate", type=number, required=True, help="percent a year")
    p.add_argument("--months", type=int)
    p.add_argument("--payment", type=number, help="what can be paid each month, instead of the amount or the months")
    p.add_argument("--extra", type=number, default=Decimal(0))
    p.add_argument("--fee", type=number, default=Decimal(0))
    p.add_argument("--flat", action="store_true", help="the rate is charged on the first amount for the whole term")
    p.add_argument("--decimals", type=int, default=2)
    p.add_argument("--schedule", action="store_true", help="print every month")
    p.add_argument("--out", help="save every month as .xlsx or .csv")
    p.add_argument("--start", type=date.fromisoformat, help="date of the first payment, for the plan")
    a = p.parse_args()
    if [a.amount, a.months, a.payment].count(None) != 1:
        sys.exit("error: give two of these three: --amount, --months, --payment")
    if any(x is not None and x <= 0 for x in (a.amount, a.months, a.payment)) or a.rate < 0 or a.extra < 0:
        sys.exit("error: check the numbers: amount, months and payment above zero")
    cent = Decimal(1).scaleb(-a.decimals)
    money = lambda v: f"{v:,.{a.decimals}f}"
    if a.payment:
        m = a.rate / 1200
        if a.amount is None:
            a.amount = a.payment * a.months / (1 + m * a.months) if a.flat else a.payment * (1 - (1 + m) ** -a.months) / m if m else a.payment * a.months
            a.amount = a.amount.quantize(cent, ROUND_DOWN)
            print(f"{money(a.payment)} a month for {a.months} months pays for a loan of {money(a.amount)}\n")
        else:
            left = a.amount * m / a.payment
            if left >= 1:
                sys.exit(f"error: {money(a.payment)} a month does not cover the interest of {money(a.amount * m)} in the first month")
            exact = a.amount / (a.payment - a.amount * m) if a.flat else -(1 - left).ln() / (1 + m).ln() if m else a.amount / a.payment
            a.months = int((exact - Decimal("1e-9")).to_integral_value(ROUND_CEILING))
            print(f"{money(a.payment)} a month pays off {money(a.amount)} in {a.months} months\n")
    if not 0 <= a.fee < a.amount:
        sys.exit("error: the fee must be below the amount")
    if a.flat:
        interest = (a.amount * a.rate / 100 * a.months / 12).quantize(cent, ROUND_HALF_UP)
        each = ((a.amount + interest) / a.months).quantize(cent, ROUND_HALF_UP)
        pays = [each] * (a.months - 1) + [a.amount + interest - each * (a.months - 1)]
        rows = None
    else:
        monthly = a.rate / 1200
        each = level_payment(a.amount, monthly, a.months).quantize(cent, ROUND_HALF_UP)
        rows = schedule(a.amount, monthly, each, Decimal(0), cent, a.months)
        pays = [r[1] for r in rows]
    total = sum(pays)
    print(f"monthly payment      {money(each)}")
    print(f"total paid           {money(total + a.fee)}" + (f" (with the fee of {money(a.fee)})" if a.fee else ""))
    print(f"interest             {money(total - a.amount)}")
    r = true_rate(a.amount - a.fee, pays)
    print(f"true yearly rate     {r * 1200:.2f}%   (with compounding: {((1 + r) ** 12 - 1) * 100:.2f}%)")
    if a.flat:
        print(f"note: the flat {a.rate}% is charged on money already paid back; compare the true rate with other offers")
    if a.extra and rows:
        rows = schedule(a.amount, a.rate / 1200, each, a.extra, cent, a.months)
        saved = total - sum(x[1] for x in rows)
        print(f"\npaying {money(a.extra)} more each month: done in {len(rows)} months instead of {len(pays)}, saves {money(saved)}")
    elif a.extra:
        print("\nnote: with a flat rate, paying more early saves interest only if the contract says so")
    if a.out and rows:
        def day(n):
            y, k = divmod(12 * a.start.year + a.start.month - 1 + n, 12)
            return date(y, k + 1, min(a.start.day, calendar.monthrange(y, k + 1)[1]))
        save(a.out, [["month", *["date"] * bool(a.start), "payment", "interest", "principal", "still owed"], *([n, *([day(n - 1)] if a.start else []), *rest] for n, *rest in rows)], "Plan")
        print(f"\nevery month is in {a.out}")
    elif a.out:
        print("\nnote: a plan for every month is only made for loans without a flat rate")
    if a.schedule and rows:
        print("\nmonth | payment | interest | principal | still owed")
        for row in rows:
            print(" | ".join([str(row[0]), *map(money, row[1:])]))


if __name__ == "__main__":
    main()
