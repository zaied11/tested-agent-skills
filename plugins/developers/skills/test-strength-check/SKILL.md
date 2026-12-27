---
name: test-strength-check
description: "Proves whether tests would catch a bug: it puts small bugs into a copy of the code, one at a time, runs the tests, and lists the ones nobody noticed. Use after an AI wrote tests, before a refactoring, or when coverage looks good but bugs get through."
---

# Test strength check

Tests written after the code often only repeat it. They run every line, so coverage says 100%, and still pass when the code is wrong.
`scripts/test_strength.py` breaks the code on purpose and looks whether the tests turn red. It works in a copy; the user's files are never changed.
Python 3.9+, no packages.

## Steps

1. Find the shortest command that runs the tests of the code in question. Seconds matter, because it runs once for every bug.
2. Run it on the code that matters most, such as money, rights or dates:
   `python scripts/test_strength.py PROJECT --code src/cart.py --test "python -m pytest -q tests/test_cart.py"`
   For new work only the changed lines: `python scripts/test_strength.py PROJECT --changed main --test "npm test"`
3. Read the result. `is never called by the tests` comes first: write a test for that function. `never checks anything` is a test without an assertion.
4. Take the other lines one by one. Each names the change that nobody noticed and the case that is missing: the exact limit, only one of two conditions, the
   number itself. Write that test with a result you worked out from the rules, not copied from what the program prints now.
5. If you cannot say what the right result is, ask the user. It may be a real bug in the code, not a missing test.
6. Run the same command again and tell the user both numbers, before and after.

## Reading the number

Some changes make no difference, such as `<` and `<=` where both sides give the same price. Leave them and say so; 100% is not the goal. Under 60% on
important code is a warning.

## Limits

It finds missing tests, not bugs. It starts the tests many times, so point it at a few files, and never at tests that write to a real database or send
messages. For languages that are compiled, a change that does not compile counts as noticed.
