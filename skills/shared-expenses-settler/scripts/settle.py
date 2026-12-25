#!/usr/bin/env python3
"""Settle shared expenses with the fewest transfers.

  python settle.py expenses.csv
  python settle.py expenses.csv --decimals 0      for money without cents, such as IQD or JPY

CSV columns
  paid_by   who paid
  amount    how much
  for       who shares it: "Ali;Sara", with weights "Ali:2;Sara:1", or empty for everyone
  note      optional
"""
import argparse
import csv
import io
import re
import sys
from decimal import Decimal, InvalidOperation
from fractions import Fraction

sys.stdout.reconfigure(encoding="utf-8")
EXACT_LIMIT = 14


def table(f):
    """Rows of a CSV file. Semicolons and tabs work too, and a short row gets empty cells."""
    text = f.read()
    return csv.DictReader(io.StringIO(text, newline=""), delimiter=max(",;\t", key=text.split("\n", 1)[0].count), restval="")


def decimal_comma(values, mark):
    """Does this column write two and a half as 2,5? mark: what separates the columns."""
    values = [str(v or "") for v in values]
    return any(re.search(r"\d,\d\d?\D*$", v) for v in values) or mark == ";" and not any(re.search(r"\d\.\d\d?\D*$|^\D*0\.\d", v) for v in values)


def number(text, comma=False):
    """1,250.50 and 1.250,50 and ١٢٥٠ all work; comma decides the unclear case 1,250."""
    t = re.sub(r"[^\d.,-]", "", str(text or "").translate(str.maketrans("٠١٢٣٤٥٦٧٨٩٫٬", "0123456789.,")))
    signs = re.findall("[.,]", t)
    if len(set(signs)) == 2:
        point = signs[-1]
    elif len(signs) > 1:
        point = "." if signs[0] == "," else ","
    elif signs and not re.search(r"[.,]\d{3}$", t):
        point = signs[0]
    else:
        point = "," if comma else "."
    return Decimal(t.replace("." if point == "," else ",", "").replace(point, "."))


def read(path, decimals):
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = table(f)
        rows = list(reader)
    if not rows or not {"paid_by", "amount"} <= set(rows[0]):
        sys.exit("error: the file needs the columns paid_by and amount (for and note are optional)")
    out, people = [], []
    comma = decimal_comma([r["amount"] for r in rows], reader.reader.dialect.delimiter)
    for n, r in enumerate(rows, 2):
        who = (r["paid_by"] or "").strip()
        if not who:
            sys.exit(f"error: line {n}: paid_by is empty")
        try:
            units = number(r["amount"], comma) * 10 ** decimals
            shares = {}
            for part in filter(None, (p.strip() for p in (r.get("for") or "").replace("؛", ";").split(";"))):
                name, _, weight = part.partition(":")
                shares[name.strip()] = Fraction(weight.strip() or "1")
        except (InvalidOperation, ValueError):
            sys.exit(f"error: line {n}: cannot read the amount or the shares")
        if units != units.to_integral_value():
            sys.exit(f"error: line {n}: {r['amount']} has more than {decimals} decimals")
        if any(w < 0 for w in shares.values()) or (shares and not sum(shares.values())):
            sys.exit(f"error: line {n}: weights must be positive")
        out.append((who, int(units), shares))
        people += [who, *shares]
    return out, list(dict.fromkeys(people))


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
    a = p.parse_args()
    expenses, people = read(a.file, a.decimals)
    money = lambda v: f"{Decimal(v) / 10 ** a.decimals:,.{a.decimals}f}"
    paid, share = balances(expenses, people)
    balance = {n: paid[n] - share[n] for n in people}
    transfers, exact = settle(balance)
    print(f"{len(expenses)} costs, {money(sum(paid.values()))} in total, {len(people)} people\n")
    for who, to, amount in transfers:
        print(f"{who} pays {to} {money(amount)}")
    if not transfers:
        print("Nobody owes anything.")
    print("\nname | paid | share | balance")
    for n in people:
        print(f"{n} | {money(paid[n])} | {money(share[n])} | {'+' if balance[n] > 0 else ''}{money(balance[n])}")
    if not exact:
        print(f"\nnote: more than {EXACT_LIMIT} open balances, so a shorter list may exist")


if __name__ == "__main__":
    try:
        main()
    except (UnicodeDecodeError, csv.Error):
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
