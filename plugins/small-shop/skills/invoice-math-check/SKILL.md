---
name: invoice-math-check
description: "Recalculates an invoice line by line (quantities, discounts, one or two taxes, rounding) and names the exact place where the total goes wrong. Works for VAT, GST and sales tax. Use before paying or sending an invoice."
---

# Invoice math check

`scripts/invoice_check.py` recalculates an invoice and compares it with the printed numbers. Python 3.9+, no packages.

## Steps

1. If the invoice is an Excel or CSV file, use it as it is and name its columns:
   `--columns "qty=Menge, unit_price=Einzelpreis"`. Otherwise copy the lines into a CSV: `description, qty, unit_price`, and
   if the invoice shows them `discount` (an amount, or `10%`), `tax` (a rate per line) and `line_total`. Read the numbers
   twice from a photo or PDF; a misread digit looks like an invoice error.
2. Run it with the totals that are printed on the invoice:
   `python scripts/invoice_check.py lines.csv --tax 15 --subtotal 200.00 --tax-amount 30.00 --total 230.00`.
   - `--tax 9+9` for two taxes that are rounded separately, such as CGST and SGST in India or GST and PST in Canada
   - `--tax-included` when the prices already contain the tax
   - `--decimals 0` for yen, won or rupiah, `--decimals 3` for dinars of Kuwait or Tunisia
3. Report the first wrong number and by how much, then the likely reason the script gives.
4. If only the rounding differs, say so: rounding the tax per line or once at the end are both common, and a cent of
   difference is not a mistake. Totals paid in cash are often rounded to 0.05, 0.10 or a whole unit; the script says when
   that explains the difference.

## Limits

It checks arithmetic, not whether the tax rate, the prices or the company are right. It is not tax advice. A changed bank
account on an invoice should be confirmed by phone, whatever the arithmetic says.
