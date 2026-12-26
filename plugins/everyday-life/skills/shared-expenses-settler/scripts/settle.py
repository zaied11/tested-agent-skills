#!/usr/bin/env python3
"""Settle shared expenses with the fewest transfers.

  python settle.py expenses.xlsx
  python settle.py expenses.csv --decimals 0              for money without cents, such as JPY or KRW
  python settle.py trip.csv --rate TRY=0.021 --rate USD=0.92      costs in several currencies, everything settled in one
  python settle.py trip.csv --people "Dina;Emil"          people who paid nothing and are not named in the table

Columns of the table (Excel, OpenDocument or CSV)
  paid_by   who paid
  amount    how much
  for       who shares it: "Ana;Ben" or "Ana, Ben", with weights "Ana:2;Ben:1", or empty for everyone
  currency  only when --rate is used; empty means the currency in which everything is settled
  note      optional
"""
import argparse
import re
import sys
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from difflib import SequenceMatcher
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from figures import decimal_comma, number
from files import fields, save

EXACT_LIMIT = 14


def rates(given):
    """{currency: value of one unit}, from "TRY=0.021"."""
    out = {}
    for text in given:
        name, _, value = text.partition("=")
        try:
            out[name.strip().upper()] = Decimal(value.strip().replace(",", "."))
        except InvalidOperation:
            sys.exit(f"error: write a rate like USD=0.92, not {text}")
        if out[name.strip().upper()] <= 0:
            sys.exit(f"error: the rate of {name} must be more than 0")
    return out


def names_in(cell):
    """The people in a cell. "Ana;Ben" and "Ana, Ben" both mean two."""
    cell = cell.replace("：", ":")
    return [p.strip() for p in re.split("[;؛；、\n]" if re.search("[;؛；、\n]", cell) else "[,،，+&]", cell) if p.strip()]


def read(path, decimals, rate, others, columns):
    """(expenses as (who, cents, shares), people, {foreign currency: sum})"""
    rows = fields(path, ("paid_by", "amount"), columns)
    money = {r.get("currency", "").upper() for _, r in rows} - {""}
    if len(money - set(rate)) > 1:
        sys.exit(f"error: the costs are in {', '.join(sorted(money))}. Choose the one in which everything is settled and give the value of one unit of each other currency in it, such as --rate {sorted(money)[0]}=0.92")
    out, people, foreign, known = [], [], {}, {}
    same = lambda name: known.setdefault(re.sub(r"\s+", " ", name).casefold(), name)  # ana and Ana are one person
    comma = decimal_comma([r["amount"] for _, r in rows], rows.mark)
    for n, r in rows:
        who, unit = r["paid_by"], r.get("currency", "").upper()
        if not who:
            sys.exit(f"error: line {n}: paid_by is empty")
        try:
            who, amount, shares = same(who), number(r["amount"], comma), {}
            for part in names_in(r.get("for", "")):
                name, _, weight = part.partition(":")
                shares[same(name.strip())] = Fraction(weight.strip().replace(",", ".") or "1")
        except (InvalidOperation, ValueError):
            sys.exit(f"error: line {n}: cannot read the amount or the shares. Write amounts in full, such as 30000 for 30k or 3万")
        units = amount * 10 ** decimals
        if unit in rate:
            foreign[unit] = foreign.get(unit, 0) + amount
            units = (units * rate[unit]).quantize(Decimal(1), ROUND_HALF_UP)
        elif units != units.to_integral_value():
            sys.exit(f"error: line {n}: {r['amount']} has more than {decimals} decimals")
        if any(w < 0 for w in shares.values()) or (shares and not sum(shares.values())):
            sys.exit(f"error: line {n}: weights must be positive")
        out.append((who, int(units), shares))
        people += [who, *shares]
    return out, list(dict.fromkeys([*people, *map(same, others)])), foreign


def balances(expenses, people):
    """What each person paid and should carry, in whole cents. Odd cents go to whoever got the fewest so far."""
    paid, share, extra = (dict.fromkeys(people, 0) for _ in range(3))
    for who, units, shares in expenses:
        shares = shares or dict.fromkeys(people, Fraction(1))
        total = sum(shares.values())
        exact = {n: units * w / total for n, w in shares.items()}
        whole = {n: int(v // 1) for n, v in exact.items()}
        left = units - sum(whole.values())
        for n in sorted(exact, key=lambda n: (whole[n] - exact[n], extra[n]))[:left]:
            whole[n] += 1
            extra[n] += 1
        paid[who] += units
        for n, v in whole.items():
            share[n] += v
    return paid, share


def groups(open_items):
    """Split the balances into as many groups that sum to zero as possible; each group of k needs k-1 transfers."""
    n = len(open_items)
    if n > EXACT_LIMIT:
        return [open_items], False
    sums, best, came = [0] * (1 << n), [0] * (1 << n), [0] * (1 << n)
    for m in range(1, 1 << n):
        low = m & -m
        sums[m] = sums[m ^ low] + open_items[low.bit_length() - 1][1]
        k, top = m, -1
        while k:
            bit = k & -k
            k ^= bit
            if best[m ^ bit] > top:
                top, came[m] = best[m ^ bit], m ^ bit
        best[m] = top + (sums[m] == 0)
    out, cur, m = [], [], (1 << n) - 1
    while m:
        cur.append(open_items[(m ^ came[m]).bit_length() - 1])
        m = came[m]
        if sums[m] == 0:
            out.append(cur)
            cur = []
    return out, True


def settle(balance):
    transfers, parts, exact = [], *groups([(n, v) for n, v in balance.items() if v])
    for part in parts:
        owes = sorted(([n, -v] for n, v in part if v < 0), key=lambda x: -x[1])
        gets = sorted(([n, v] for n, v in part if v > 0), key=lambda x: -x[1])
        while owes and gets:
            amount = min(owes[0][1], gets[0][1])
            transfers.append((owes[0][0], gets[0][0], amount))
            for side in (owes, gets):
                side[0][1] -= amount
                if not side[0][1]:
                    side.pop(0)
    return sorted(transfers), exact


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("--decimals", type=int, default=2)
    p.add_argument("--rate", action="append", default=[], metavar="USD=0.92", help="value of one unit of another currency; may be repeated")
    p.add_argument("--people", default="", metavar="NAMES", help="more people who share the costs that are for everyone")
    p.add_argument("--columns", help='other column names in the file, such as "paid_by=Zahler, amount=Betrag"')
    p.add_argument("--out", help="also save the result as .xlsx or .csv")
    a = p.parse_args()
    rate = rates(a.rate)
    expenses, people, foreign = read(a.file, a.decimals, rate, names_in(a.people), a.columns)
    money = lambda v: f"{Decimal(v) / 10 ** a.decimals:,.{a.decimals}f}"
    paid, share = balances(expenses, people)
    balance = {n: paid[n] - share[n] for n in people}
    transfers, exact = settle(balance)
    print(f"{len(expenses)} costs, {money(sum(paid.values()))} in total, {len(people)} people: {', '.join(people)}")
    for unit, amount in foreign.items():
        print(f"{unit} {amount:,} at {rate[unit]} each")
    print()
    for who, to, amount in transfers:
        print(f"{who} pays {to} {money(amount)}")
    if not transfers:
        print("Nobody owes anything.")
    print("\nname | paid | share | balance")
    for n in people:
        print(f"{n} | {money(paid[n])} | {money(share[n])} | {'+' if balance[n] > 0 else ''}{money(balance[n])}")
    if a.out:
        real = lambda v: Decimal(v) / 10 ** a.decimals
        save(a.out, [["pays", "to", "amount"], *([w, t, real(v)] for w, t, v in transfers), [], ["name", "paid", "share", "balance"], *([n, real(paid[n]), real(share[n]), real(balance[n])] for n in people)])
        print(f"\nsaved in {a.out}")
    for i, x in enumerate(people):
        for y in people[i + 1:]:
            if min(len(x), len(y)) > 2 and SequenceMatcher(None, x.casefold(), y.casefold()).ratio() > 0.8:
                print(f"\nnote: {x} and {y}: two people, or one written in two ways?")
    if not exact:
        print(f"\nnote: more than {EXACT_LIMIT} open balances, so a shorter list may exist")


if __name__ == "__main__":
    main()
