---
name: bug-halving
description: "Corners a bug together with the user by cutting in half what could cause it: a large file, the versions since it still worked, or the list of plugins, settings and tests. Use for a bug in big data, one that came with an update, or one that comes and goes."
---

# Bug halving

Reading code and guessing is slow. Cutting the suspects in half is fast: each try answers for half of them at once. You choose the half and keep the table;
the user does each try and tells you what happened. This skill starts nothing itself.

| Suspects | Tries at most |
|---|---|
| 10 | 4 |
| 100 | 7 |
| 1,000 | 10 |
| 10,000 | 14 |
| 1,000,000 | 20 |

## Steps

1. Find with the user one short test that shows this bug and nothing else: a click, a file that is opened, a command. Write down exactly what is wrong to
   see, with the words of the error. All other steps rest on it.
2. Does it always happen? Ask the user to repeat the test ten times. If it comes and goes, read the section below first.
3. Say what the suspects are:
   - **The input.** A file with many rows works badly: cut the file.
   - **The history.** It worked in an older version: cut the time between.
   - **The parts.** It happens only with everything switched on: cut the list of plugins, settings, tests or packages.
4. Say which half to take away, always in a copy, and ask for the result of the test.
   - The same error: go on with the half that is left.
   - No error: the cause was in the other half. Take that one.
   - Another error: that is a different bug. Put the piece back that caused it and cut somewhere else.
5. If neither half alone shows it, two things work together. Keep the first half whole and cut the second, then the other way round.
6. Write each try into a table: what was left, what happened. After a break nobody has to begin again.
7. Stop when taking away anything more makes the bug disappear. This is the smallest case.
8. Now read the code with the smallest case in hand. Say what you expect to see if your idea is right, look, and repair the cause, not the message.
9. Turn the smallest case into a test. It has to fail without the repair and pass with it. Then ask for step 2 again.

For the history git keeps the books itself. The user types `git bisect start`, `git bisect bad`, `git bisect good v1.2`, then after each try `good` or `bad`,
and `git bisect reset` at the end.

## Bugs that come and go

A good try proves little then. How many good tries in a row make it 95% sure that a repair works:

| It fails in | Good tries in a row |
|---|---|
| 1 of 2 | 5 |
| 1 of 4 | 11 |
| 1 of 5 | 14 |
| 1 of 10 | 29 |
| 1 of 20 | 59 |
| 1 of 50 | 149 |
| 1 of 100 | 299 |

Make it happen more often first: slower network, many at the same time, another order, a clock shortly before midnight, an empty memory.

## Example

An import of 2,000 orders stops with "invalid amount".

| Try | What was left | What happened |
|---|---|---|
| 1 | orders 1 to 1,000 | works |
| 2 | 1,001 to 1,500 | the same error |
| 3 | 1,001 to 1,250 | works |
| 4 | 1,251 to 1,375 | the same error |

After 11 tries one order is left. Then its fields are cut in the same way: only the amount matters, and it is `1.250,00`. The program reads amounts with a
point only. The test for the repair is one order with this amount.

## Limits

Never try on real customers, real payments or the only copy. A small case can show a neighbor of the real bug: compare its error with the first one.
