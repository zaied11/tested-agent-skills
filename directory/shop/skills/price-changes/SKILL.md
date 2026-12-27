---
name: price-changes
description: "Raises or lowers the prices of a list by a percentage or an amount and rounds them well: to 0.05, to .99, or for currencies without small coins. Names prices that did not move or no longer pay. Use for a new price list or a sale."
---

# Price changes

## Steps

1. Ask three things: by how much, how the new prices should be rounded, and which products stay as they are.
2. New price = old price × (100 + change) ÷ 100. For -15% that is × 85 ÷ 100.
3. Round:
   - to a step, such as 0.05: divide by the step, round to a whole number, multiply again
   - to an ending, such as .99: take 0.99 off, round to a whole number, add 0.99 again
   - to whole numbers, tens or hundreds where nobody uses small coins
4. If the costs are known, compare: left = price - cost. Name every product that would be sold below its cost.
5. Show old and new price side by side. Say which prices did not move, because with a coarse step cheap things can stay the same.
6. For a list that is too long for the conversation give the formula for the spreadsheet: `=ROUND(A2*1.08/0.05,0)*0.05` for a step,
   `=ROUND(A2*1.08-0.99,0)+0.99` for an ending. Tell the user to keep the old prices in a column of their own.
7. For a sale in the EU: next to the new price has to stand the lowest price of the last 30 days before the sale, not a list price.

## There and back

A discount is not undone by the same percentage. After 20% off, 100 has become 80, and 20% on top gives only 96.

| Taken off | Needed to get back |
|---|---|
| 5% | 5.3% |
| 10% | 11.1% |
| 15% | 17.6% |
| 20% | 25% |
| 25% | 33.3% |
| 30% | 42.9% |
| 40% | 66.7% |
| 50% | 100% |

## The smallest amount in cash

| Currency | Smallest amount |
|---|---|
| Swiss francs, Canadian dollars | 0.05 |
| Danish kroner | 0.50 |
| Swedish kronor, Norwegian kroner, Czech koruna | 1 |
| Hungarian forints | 5 |

Yen, won, Vietnamese dong, Chilean pesos and Indonesian rupiah are written without decimals. The dinars of Kuwait, Bahrain, Jordan, Libya and Tunisia and the rial of
Oman have three.

## Example

8% more, rounded to 0.05 or to .99:

| Old | × 1.08 | To 0.05 | To .99 |
|---|---|---|---|
| 12.50 | 13.50 | 13.50 | 13.99 |
| 3.20 | 3.456 | 3.45 | 2.99 |
| 89.00 | 96.12 | 96.10 | 95.99 |
| 0.95 | 1.026 | 1.05 | 0.99 |

With .99 the price of 3.20 goes **down** to 2.99 although all prices were to go up. Say so, and propose 3.49 or 3.99.

## Limits

This knows nothing about competitors, about contracts with fixed prices, or about what customers will accept.
