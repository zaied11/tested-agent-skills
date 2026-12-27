---
name: test-gaps
description: "Finds what tests do not notice: puts a small mistake into each important line in thought and looks for the test that would fail. Use when all tests pass but the trust is missing, before a refactoring, or after an AI wrote the tests."
---

# Test gaps

Tests written after the code often only repeat it. They touch every line, so the coverage says 100%, and they still pass when the code is wrong. A good test
is one that fails when the code is wrong. So ask of every important line: if it were wrong, which test would tell me?

## Steps

1. Choose the code that matters most: money, rights, dates, deleting, everything that was changed last. Not the whole project.
2. Read its tests. Note first: functions that no test calls, and tests that check nothing, or only that no error came.
3. Go through the code line by line. For each line that decides or calculates, take the small mistakes from the table and look for the test that would
   turn red. Work it out with the numbers of that test; do not guess.
4. Write down each mistake that no test would notice, with the case that is missing.
5. Write the missing tests and show them. Work out the expected result from the rule, never copy it from what the program prints now. If you cannot say what
   the right result is, ask the user: it may be a real bug.
6. This check only reads and starts nothing. Tell the user how to prove two or three of the new tests: put the mistake into the code, start the tests, see
   them fail, take the mistake out again.
7. Tell the user the number of mistakes you tried in thought, how many the old tests notice, and how many the new ones add.

## Small mistakes to try

| In the code | The mistake | The missing test is usually |
|---|---|---|
| `<`, `<=`, `>`, `>=` | with and without the equal sign | the exact limit: 100 when the rule says "from 100" |
| `==`, `!=` | the opposite | a case where the two are not equal |
| and, or | one for the other | only one of the two conditions is true |
| `+`, `-`, `*`, `/` | one for the other | the result itself, with numbers for which the two differ; 2 and 2 give 4 both ways |
| a number such as 0.19 or 30 | one more, one less | a result that depends on it |
| true, false | the other one | both settings |
| `break`, `return` in a loop | left out | two matches in the list |
| sorting | the other direction, or none | three values in the wrong order |
| rounding | up instead of down, each line instead of the sum | an amount that ends in half a cent |
| a call that saves or sends | left out | looks into the storage or the outbox, not only at the answer |
| the empty case | treated like the others | an empty list, an empty text, nothing at all |

## Example

The rule: from 100 on shipping is free, below it costs 5. The code: `shipping = 0 if total >= 100 else 5`. The tests: a total of 150 gives 0, a total of 20
gives 5.

- `>` instead of `>=`: both tests still pass. Missing: a total of exactly 100 gives 0.
- 101 instead of 100: both still pass. The same new test notices it.
- 99 instead of 100: both still pass. Missing: a total of 99.99 gives 5.
- 6 instead of 5: the test with 20 fails. Noticed.

Four mistakes, one noticed. With the two new tests all four.

## Limits

Some mistakes make no difference, such as `<` and `<=` where both sides give the same price. Leave them and say so. This finds missing tests, not wrong rules.
