---
name: pilot-size-planner
description: 'Tells how many people must test an app, device or method before a success rate can be claimed, and what a small test really proves. Use when planning a pilot, or for "it worked 10 out of 10".'
---

# Pilot size planner

Ten good results out of ten feel like 100%. They prove about 74%. `scripts/pilot_size.py` does this arithmetic exactly.
It needs Python 3.9+ and nothing else.

## Steps

1. Agree with the user on what counts as a good result before any test, for example "within 2 mm of the tape".
2. Planning a test: `python scripts/pilot_size.py need 90` prints how many people prove a 90% success rate, with 0 to 3
   bad results allowed.
3. Judging a finished test: `python scripts/pilot_size.py proves 27 29`.
4. Repeat the sentence it prints, with its confidence. Do not round it up.

Count people, not attempts: one person who tests ten times counts once. A failed attempt counts as a bad result. A result
holds for people like those who tested: another country, age group or phone may need its own test.

## Limits

It counts good and bad results. It does not read measurement files, find a constant error, or compare two versions; for
two versions use a paired test on the same people.
