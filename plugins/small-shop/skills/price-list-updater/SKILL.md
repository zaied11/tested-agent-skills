---
name: price-list-updater
description: "Changes the prices of a whole list by a percentage or amount with clean rounding (to 250, 0.05, or ending in .99) and warns when a margin gets too small. Use for price updates, sales, or تعديل قائمة الأسعار."
---

# Price list updater

`scripts/update_prices.py` writes a new price list and never changes the original. Python 3.9+, no packages.

## Steps

1. Ask three things: how much, how prices should be rounded, and which products are excluded.
2. Run it on the CSV, for example:
   - `python scripts/update_prices.py prices.csv --change +8% --round 250 -o new.csv` (cash prices in Iraqi dinars)
   - `--change -15% --ending 0.99` for a sale, `--change +500` for a fixed amount
   - `--only "category=Shoes"` for part of the list
   - `--cost-column cost --min-margin 20` to be warned about prices that no longer pay
3. Show the summary and five sample rows before the user uses the file. Say which prices did not move: with coarse
   rounding, cheap items can stay the same.

The new file keeps every column, the currency signs and the decimal comma or point, and adds `old_price`, so the change can be
checked or undone.

## Limits

It does not know about competitors or legal rules. In many countries a sale must state the lowest earlier price; keep
`old_price` for that.
