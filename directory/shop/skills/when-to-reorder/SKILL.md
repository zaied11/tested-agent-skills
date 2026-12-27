---
name: when-to-reorder
description: "Finds the stock level at which a product has to be ordered again and how much to order, from the sales of the last weeks and the delivery time, with a reserve that is worked out and not guessed. Use when shelves are often empty or money lies in stock."
---

# When to reorder

Order when the stock is just enough for the time until the delivery comes, plus a reserve for weeks that are better than usual.

## Steps

1. Ask for the sales of each of the last 8 to 13 weeks, the stock now, what is on its way already, and how many weeks a delivery takes, in the bad case and not in
   the good one.
2. Ask whether the product was ever sold out in that time. A week without stock looks like a week without customers: leave it out.
3. Average = all sales ÷ number of weeks.
4. Spread: for each week take the difference to the average and square it; add these squares, divide by the number of weeks, and take the square root.
5. Reserve = safety number × spread × root of the delivery time in weeks. Both are in the tables. Round up.
6. **Order at** = average × delivery time + reserve.
7. **Order quantity** = average × (delivery time + weeks that the order shall last) + reserve - stock now - on its way.
8. Before the user orders, ask about what the past cannot show: a holiday, the end of a season, the smallest order that the supplier takes.

| Stock lasts through a delivery | Safety number |
|---|---|
| 80 times out of 100 | 0.84 |
| 90 times out of 100 | 1.28 |
| 95 times out of 100 | 1.64 |
| 98 times out of 100 | 2.05 |
| 99 times out of 100 | 2.33 |

| Delivery in weeks | 1 | 2 | 3 | 4 | 5 | 6 | 8 | 10 | 12 |
|---|---|---|---|---|---|---|---|---|---|
| Root | 1.00 | 1.41 | 1.73 | 2.00 | 2.24 | 2.45 | 2.83 | 3.16 | 3.46 |

95 is a good start. A higher number means more money on the shelf: take it only for things that customers come for.

**Slow products**, with fewer than about 5 sales in the whole time: the rule does not fit. Take as order level the most that was ever sold within one delivery
time.

## Example

Sales of eight weeks: 21, 18, 25, 20, 23, 17, 24, 20. A delivery takes 2 weeks. Stock now 55, nothing on its way. An order shall last 4 weeks.

- Average: 168 ÷ 8 = 21 a week, which is 3 a day.
- Differences: 0, -3, 4, -1, 2, -4, 3, -1. Squares: 0, 9, 16, 1, 4, 16, 9, 1, together 56. 56 ÷ 8 = 7, and the root of 7 is 2.65.
- Reserve for 95 out of 100: 1.64 × 2.65 × 1.41 = 6.1, rounded up 7.
- Order at: 21 × 2 + 7 = **49**. Now there are 55, so in 2 days.
- Quantity: 21 × (2 + 4) + 7 - 55 = **78**.

## Limits

The past weeks are all it knows. For products that spoil, compare the quantity with the date on the package.
