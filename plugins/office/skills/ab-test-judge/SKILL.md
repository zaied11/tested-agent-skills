---
name: ab-test-judge
description: "Says whether an A/B test really has a winner, how big the difference could be, and how many visitors a test needs before it starts. Use for landing pages, prices, emails, ads or app screens in any market."
---

# A/B test judge

`scripts/ab_test.py` gives a verdict with the range the true difference may lie in. Python 3.9+, no packages.

## Steps

1. Before a test: `python scripts/ab_test.py plan 5 6` prints how many visitors each version needs to notice a rise from
   5% to 6%. Fix that number and the end date before the start.
2. After it: `python scripts/ab_test.py judge 120/2400 156/2380` (buyers/visitors for A, then B).
3. Report the range first, not the single number: "B is between 0.2 and 2.8 points better".
4. If the verdict is "no winner yet", say what that means: the test did not show that both are equal, only that it is too
   small to tell.

## Honest testing

- Do not stop on the first good day. Looking every day and stopping at a win produces false winners.
- Count people, not clicks: one person who comes back five times is one visitor.
- Testing five versions or ten goals at once makes a lucky winner likely; ask for the one goal that was chosen before.
- A winner in one country or language may lose in another. Test there before changing it everywhere.
- If the script warns about uneven groups, the test is broken and its result should not be used.
