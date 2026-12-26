#!/usr/bin/env python3
"""Loan payments, total interest and the true yearly rate.

  python loan.py --amount 10000 --rate 8 --months 36
  python loan.py --amount 10000 --rate 6 --months 36 --flat --fee 150
  python loan.py --amount 10000 --rate 8 --months 36 --extra 50 --schedule
"""
import argparse
import sys
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, getcontext

sys.stdout.reconfigure(encoding="utf-8")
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
    for name, needed, default in (("amount", True, None), ("rate", True, None), ("extra", False, 0), ("fee", False, 0)):
        p.add_argument(f"--{name}", type=number, required=needed, default=Decimal(default or 0))
    p.add_argument("--months", type=int, required=True)
    p.add_argument("--flat", action="store_true", help="the rate is charged on the first amount for the whole term")
    p.add_argument("--decimals", type=int, default=2)
    p.add_argument("--schedule", action="store_true")
    a = p.parse_args()
    if a.amount <= 0 or a.months < 1 or a.rate < 0 or a.extra < 0 or not 0 <= a.fee < a.amount:
        sys.exit("error: check the numbers: amount and months above zero, fee below the amount")
    cent = Decimal(1).scaleb(-a.decimals)
    money = lambda v: f"{v:,.{a.decimals}f}"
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
    if a.schedule and rows:
        print("\nmonth | payment | interest | principal | still owed")
        for row in rows:
            print(" | ".join([str(row[0]), *map(money, row[1:])]))


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
