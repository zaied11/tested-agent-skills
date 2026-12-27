---
name: split-test
description: "Judges a test of two versions of a page, mail or price: how many people it needs, whether B is really better, and the range in which the true difference lies. Use before a test starts, or when somebody wants to stop it on a good day."
---

# Split test

Two versions always differ a little, by luck alone. The question is not which number is larger, but whether the difference is larger than luck.

## Before the test

1. Ask for the one goal that counts, such as an order, and for its rate today.
2. Ask for the smallest rise that would be worth the work, and look up the number of visitors in `references/visitors.md`. It is mostly far more than people expect.
3. Divide by the visitors of a day. If the test would take months, say so: test a bigger change, or decide without a test.
4. Write down the goal, the number and the last day before it starts. Take whole weeks, because weekends differ.

## After the test

1. Ask for visitors and buyers of both versions. People count, not clicks: somebody who comes back five times is one visitor.
2. If both should have got the same number of visitors: is the difference of the visitors larger than 3 × the root of all visitors? Then something was broken,
   and the result must not be used.
3. Rate = buyers ÷ visitors × 100, for each version.
4. Spread of each version = rate × (100 - rate) ÷ visitors. Add both, take the square root, multiply by 1.96.
5. The true difference lies between (B - A) minus this number and (B - A) plus this number, 95 times out of 100.
6. Both ends above zero: B is better. Both below: A is better. Zero in between: **no winner yet**.
7. Say the range first and not the single number. "No winner yet" does not mean that both are equal. It means that the test was too small to tell.

Honest testing: do not stop on the first good day. Whoever looks every day and stops at a win finds winners that are none. With five goals or five versions one
of them wins by luck sooner or later.

## Examples

**A winner.** A: 120 buyers of 2,400 visitors. B: 156 of 2,380.

- Rates: 5.00% and 6.55%. The difference is 1.55 points.
- Spread: 5.00 × 95.00 ÷ 2,400 = 0.198 and 6.55 × 93.45 ÷ 2,380 = 0.257, together 0.455. The root is 0.675, times 1.96 is 1.32.
- From 1.55 - 1.32 = 0.23 to 1.55 + 1.32 = 2.87. Both are above zero: **B is better, by 0.2 to 2.9 points.**

**No winner.** A: 48 of 1,000. B: 57 of 1,010.

- Rates: 4.80% and 5.64%. The difference is 0.84 points.
- Spread: 0.457 + 0.527 = 0.984. The root is 0.992, times 1.96 is 1.94.
- From -1.10 to 2.78. Zero lies in between: **no winner yet.** To notice a rise from 5% to 6% each version needs about 8,200 visitors, and here there were 1,000.

## Limits

With fewer than about 10 buyers in a version this calculation is too rough. A winner in one country or season can lose in another.
