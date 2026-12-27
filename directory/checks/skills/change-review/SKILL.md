---
name: change-review
description: "Reviews a code change for what it did quietly: weaker tests, removed code that is still used, swallowed errors, switched-off checks, keys, forgotten files. Use before a commit, on a pull request, or on work that an AI did alone."
---

# Change review

A change can pass all tests because it changed the tests. Look for the quiet places first, in the order of this page, then for everything else.

## Steps

1. Take the whole change as the user gives or shows it: all files, also new and deleted ones. If something is missing, ask for it. With git, `git status` and
   `git diff HEAD` show it, for a branch `git diff main...HEAD`. This review only reads: it starts nothing and changes nothing.
2. Say in one sentence what the change is for. If you cannot, ask. Everything that does not serve this sentence needs a reason.
3. Go through the four tables. For each row look at every file, and note file and line.
4. Then read the logic. What happens with empty, very large and wrong input? What happens when it stops halfway? Who else uses this function?
5. Report the findings, the most serious first: file and line, what goes wrong, for whom, and the smallest repair. Leave out matters of taste.
6. If nothing is wrong, say so, and say what you did not look at.

## Broken: repair first

| Look for | How to be sure |
|---|---|
| a function, class, file or setting that was removed or renamed | search the whole project for the old name |
| a function that needs one more value than before | search for its name with an opening bracket and look at every call |
| marks of a merge conflict | search for a line of seven `<` |
| a key, a password, an address with a password in it | name the place, do not repeat it; it has to be changed, not only deleted, once it was pushed |

## Weaker: each one needs a reason

| Look for | Why it matters |
|---|---|
| the expected result in a test was changed together with the code | right when the rule changed, wrong when it was only adapted to what the program prints |
| fewer checks in a test than before, a deleted test file | the mistake it guarded against can come back |
| `skip`, `only`, `xit`, `todo`, a test turned into a remark | the test, or all the others, no longer count |
| a check that is always true, such as comparing a value with itself | it looks like a test and is none |
| a larger tolerance, a longer waiting time, more repetitions | the real cause stays |
| a caught error with nothing after it | nobody will ever hear of it |
| wrong input that was refused before and now is not | look for removed `if … throw`, `raise`, `return` at the top of a function |
| a rule for types or style that was switched off, a lower limit for coverage | one place becomes many |
| checks of certificates that were switched off | the program no longer knows whom it talks to |
| code that behaves differently when it is tested | the test no longer tests the real thing |

## Forgotten: belongs to this change

| Look for | What is missing |
|---|---|
| new logic and not one changed test | a test that fails without the change |
| a new package | the lock file; and is the name right, is it kept up to date, does its license fit? |
| a new setting | a line in the example file, such as `.env.example`, and in the instructions |
| a database step that exists already and was edited | a new step; databases that had the old one will not take it again |
| changed behavior | the documentation that still describes the old one |

## Left over: probably meant to go

Printing for debugging, code turned into remarks, folders of one computer such as `C:\Users\name`, notes such as "fix later", large files, files that a
build makes.

## Limits

Reading does not replace the tests; the user starts those. Names that are put together while the program works cannot be found by searching.
