#!/usr/bin/env python3
"""Break-even point, margin and the real price of a discount.

  python break_even.py --price 25 --cost 14 --fixed 1200
  python break_even.py --price 25 --cost 14 --fixed 1200 --target 500 --discount 10
"""
import argparse
import sys
from decimal import Decimal, InvalidOperation, ROUND_CEILING

sys.stdout.reconfigure(encoding="utf-8")
up = lambda v: int(v.to_integral_value(ROUND_CEILING))


def amount(text):
    """25.50 and 25,50 are the same; 1,200 is refused, because it means 1.2 in one country and 1200 in the next."""
    try:
        t = text.replace(" ", "")
        if t.count(",") == 1 and "." not in t and len(t) - t.index(",") != 4:
            t = t.replace(",", ".")
        return Decimal(t)
    except InvalidOperation:
        raise argparse.ArgumentTypeError(f"write {text!r} without a sign between the thousands, such as 1250 or 25.50")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("price", "cost", "fixed"):
        p.add_argument(f"--{name}", type=amount, required=True)
    p.add_argument("--target", type=amount, default=Decimal(0), help="wanted profit on top of the costs")
    p.add_argument("--discount", type=amount, help="planned discount in percent")
    p.add_argument("--days", type=int, default=26, help="selling days in the period (default 26, a month with one day off a week)")
    p.add_argument("--decimals", type=int, default=2)
    a = p.parse_args()
    if a.price <= 0 or a.cost < 0 or a.fixed < 0 or a.days < 1:
        sys.exit("error: the price must be above zero and the costs not below zero")
    money = lambda v: f"{v:,.{a.decimals}f}"
    left = a.price - a.cost
    print(f"left per unit    {money(left)}")
    if left <= 0:
        sys.exit("Every sale loses money. No volume fixes that: raise the price or lower the cost of a unit.")
    print(f"margin           {left / a.price * 100:.1f}% of the price")
    print(f"markup           {left / a.cost * 100:.1f}% on the cost" if a.cost else "markup           no unit cost")
    goals = [("to cover the costs", a.fixed)] + ([(f"to also earn {money(a.target)}", a.fixed + a.target)] if a.target else [])
    for label, goal in goals:
        n = up(goal / left)
        print(f"{label}: {n:,} units, {money(n * a.price)} in sales, {up(Decimal(n) / a.days):,} a day over {a.days} days")
    goal = goals[-1][1]
    print("\nprice | left per unit | units needed")
    for change in (-10, -5, 0, 5, 10):
        price = a.price * (100 + change) / 100
        print(f"{money(price)} ({change:+d}%) | {money(price - a.cost)} | {f'{up(goal / (price - a.cost)):,}' if price > a.cost else 'never'}")
    if a.discount is not None:
        price = a.price * (100 - a.discount) / 100
        print(f"\nwith {a.discount}% off the price is {money(price)}")
        if price <= a.cost:
            print("each sale then loses money")
        else:
            print(f"to earn the same as without the discount, sales must grow by {(left / (price - a.cost) - 1) * 100:.0f}%")


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
