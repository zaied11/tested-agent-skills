---
name: price-list-updater
description: "Changes the prices of a whole list by a percentage or amount with clean rounding (to 5, 0.05, or ending in .99), in any currency and number format, and warns when a margin gets too small. Use for price updates or sales."
---

# Price list updater

`scripts/update_prices.py` writes a new price list and never changes the original. Python 3.9+, no packages.

## Steps

1. Ask three things: how much, how prices should be rounded, and which products are excluded.
2. Run it on the user's own file, Excel, OpenDocument or CSV, for example:
   - `python scripts/update_prices.py prices.xlsx --change +8% --round 0.05 -o new.xlsx`, or `--round 500` for a currency
     without small coins
   - `--change -15% --ending 0.99` for a sale, `--change +500` for a fixed amount
   - `--only "category=Shoes"` for part of the list, `--column Preis` when the column has another name
   - `--cost-column cost --min-margin 20` to be warned about prices that no longer pay
3. Show the summary and five sample rows before the user uses the file. Say which prices did not move: with coarse
   rounding, cheap items can stay the same.

An Excel file keeps its colors, formulas and other sheets when the new file ends in .xlsx too. For another sheet than the
first write `"prices.xlsx#Name of the sheet"`. The new file keeps every column, the currency signs, the decimal comma or point, separators such as 1,25,000 or 1 250,00
and native digits, and adds `old_price`, so the change can be checked or undone. If 1.250 was read as one and a quarter
instead of a thousand, or the other way round, set `--decimal ","` or `--decimal .`.

## Limits

It does not know about competitors or legal rules. In many countries a sale must state the lowest earlier price; keep
`old_price` for that.
