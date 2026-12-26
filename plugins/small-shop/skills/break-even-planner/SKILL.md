---
name: break-even-planner
description: 'Works out how many units a small business must sell to cover its costs, margin versus markup, and what a discount really costs in extra sales, in any currency. Use for pricing, sales, or "will this make money".'
---

# Break-even planner

`scripts/break_even.py` does the arithmetic exactly. Python 3.9+, no packages.

## Steps

1. Get three numbers for the same period, usually a month, in one currency:
   - **price** the customer pays, without sales tax (VAT, GST)
   - **cost** of one unit: goods, packaging, payment fees, delivery the shop pays
   - **fixed** costs that stay when nothing sells: rent, wages, subscriptions
2. Run `python scripts/break_even.py --price 25 --cost 14 --fixed 1200`. Add `--target 500` for a wanted profit and
   `--discount 10` for a planned sale. `--decimals 0` suits money without cents. A price such as 25,50 is understood.
3. Lead with units per day ("7 sales a day"), which is easier to judge than a monthly total. `--days 30` is for a shop
   that never closes; without it a month has 26 selling days.
4. For a discount, quote the extra sales needed to earn the same as before. It is usually far more than people expect.

If the cost per unit is a guess, run it again with a cost 10% higher and show both.

## Limits

One product, or one average product. It says what must be sold, not what will be sold.
