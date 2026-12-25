---
name: regex-tester
description: "Tests a regular expression against examples that must and must not match, finds patterns that can freeze a server, and names differences between Python, JavaScript and Dart. Use for any regex, or لاختبار التعابير النمطية."
---

# Regex tester

A regex that looks right often accepts too much or hangs on a long input. `scripts/regex_test.py` tests both. Python 3.9+,
no packages.

## Steps

1. Before writing a pattern, collect examples: at least three that must match and three near misses that must not. Ask the
   user for real ones.
2. Run `python scripts/regex_test.py '^\d{4}-\d{2}$' --yes 2026-12 1999-01 --no 26-12 2026-1 2026-123`. Longer lists go in a
   file with `+ text` and `- text` lines: `--cases cases.txt`.
3. Repair the pattern until everything passes, then read the tips below the result.
4. If the script says SLOW, never use the pattern on input from strangers. The usual cause is a repeated group that contains
   another repeat, such as `(a+)+`. Rewrite it so that each character can match in only one way.
5. Give the user the pattern together with its examples; they belong in the project's tests.

For email addresses, HTML and dates with rules, say that a short pattern plus a proper check (sending a mail, a parser) works
better than a long regex.

Speed is measured with Python's engine. Other engines can be slower, so treat `(\w|\d)+` and other choices that overlap as
risky even when the script stays quiet.
