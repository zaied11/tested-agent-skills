---
name: invoice-sums
description: "Recalculates an invoice line by line, finds the first wrong number and names the likely reason: a line counted twice, swapped digits, tax before the discount, or only rounding. Use before paying a bill or sending one."
---

# Invoice sums

## Steps

1. Copy the lines into a table: description, quantity, price, discount, tax rate, amount. Read every number twice from a photo or a scan. A digit that was
   misread looks exactly like a mistake of the seller.
2. Find out how numbers are written: `1.250,00` and `1,250.00` are the same. A point can stand for a thousand.
3. Work out every line: quantity × price - discount. Compare it with the printed amount.
4. Add the amounts and compare the sum with the printed subtotal.
5. Take the discount on the whole invoice off, then work out the tax for each rate: net sum × rate ÷ 100, or sum × rate ÷ (100 + rate) if the prices contain the
   tax. Two taxes, such as 9% and 9% in India or 5% and 9.975% in Quebec, are each rounded by themselves.
6. Compare tax and total.
7. Report the **first** wrong number, because the later ones follow from it. Say by how much it is wrong and look for the reason in the table.
8. If only cents differ, say that this is rounding and no mistake.

## What the difference tells

| The difference | Likely reason |
|---|---|
| exactly the amount of one line | the line was left out or counted twice |
| can be divided by 9 | two digits are swapped, such as 557.52 and 575.52 |
| exactly the tax | the tax was left out or added twice |
| the number is ten times too large or too small | the point has slipped |
| the tax fits the sum before the discount | the tax was taken before the discount |
| one or a few cents in the tax | the tax was rounded on every line and not on the sum: both are common |
| only the total, by less than 0.05, 0.50 or 1 | rounded for payment in cash |

## Examples

**A wrong total.** The bill says:

| Description | Qty | Price | Amount |
|---|---|---|---|
| Chair | 4 | 49.90 | 199.60 |
| Table | 1 | 230.00 | 230.00 |
| Delivery | 1 | 35.00 | 35.00 |

Subtotal 464.60, VAT 20% 92.92, total 575.52.

- 4 × 49.90 = 199.60, right. The sum 199.60 + 230.00 + 35.00 = 464.60 is right. 464.60 × 0.20 = 92.92 is right.
- 464.60 + 92.92 = 557.52, and the bill says 575.52. The difference is 18.00, and 1,800 cents can be divided by 9: two digits are swapped.

**Only rounding.** Three lines of 1.05 with 19%: on every line 0.1995, rounded 0.20, together 0.60. On the sum 3.15 × 0.19 = 0.5985, also 0.60. With 1.03 it is
0.20 on every line, together 0.60, but 0.59 on the sum. One cent, no mistake.

## Limits

This checks the arithmetic, not whether the rate, the prices or the company are right. It is no tax advice. If a bill names a new bank account, call the company
at a number that you had before, whatever the sums say.
