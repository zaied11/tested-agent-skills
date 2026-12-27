---
name: bug-shrinker
description: "Corners a bug by running instead of guessing: how often it fails, the smallest input that still fails, the first bad commit, the test or setting that breaks another one. Use for a bug that is hard to find, comes and goes, or needs a large file to show."
---

# Bug shrinker

Reading code and guessing is slow. `scripts/bug.py` runs a command again and again and narrows the bug down by itself: a wrong value in a table with 2,000
rows takes about 30 runs. Works with every programming language. Python 3.9+, no packages; the user's files are never changed.

## Steps

1. Find one command that fails with this bug and ends without an error when the bug is not there. Everything else depends on it. If there is none, write
   a small script that checks exactly what the user saw. With `--says "TEXT"` only failures with this text count.
2. Does it always fail? `python scripts/bug.py repeat --test "npm test -- cart" --times 30`
   When it comes and goes, the answer also says how many good runs in a row prove a repair. Add `--jobs 8` for bugs of timing.
3. Does it need a file (JSON, CSV, log, code, anything)? `python scripts/bug.py shrink order.json --test "python app.py {}"`
   `{}` becomes the name of the trial file. It writes the smallest file that still fails and says where the rest stood, such as `orders[233].items[3].qty`.
4. Did it work before? `python scripts/bug.py first --good v1.2 --test "python -m pytest -q tests/test_cart.py"`
   It tries old commits in a folder of its own and names the first bad one.
5. Does something fail only together with other things, such as tests, plugins or settings? Write them into a file, one per line:
   `python scripts/bug.py which items.txt --test "python -m pytest -q {} tests/test_cart.py"`
6. For a program that never ends add `--hangs 10`.
7. Now read the code, with the small case in hand. Say what you expect to see if your idea is right, check it, then repair the cause and not the message.
8. Turn the small case into a test. It has to fail without the repair and pass with it. Then run step 2 again.

## Limits

The command runs many times, so it must not write to a real database, send messages or cost money. A small file can show a neighbor of the real bug:
compare its error with the first one, and use `--says` if they differ. `first` follows the main line of the history, and new packages of old commits are
not installed.
