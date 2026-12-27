---
name: change-check
description: "Reads a code change before commit or merge and names what it did quietly: weaker tests, removed code that is still used, swallowed errors, switched-off checks, secrets, forgotten files. Use before a commit, on a pull request, or on work an AI did alone."
---

# Change check

A change can pass all tests because it changed the tests. `scripts/change_check.py` compares the code before and after and lists the places a tired reader
misses, in the same way every time. Python 3.9+ and git, no packages; it only reads.

## Steps

1. Run `python scripts/change_check.py PROJECT` for what is not committed yet, or the last commit when everything is. For a branch or pull request:
   `python scripts/change_check.py PROJECT --against main`
2. `BROKEN`: repair these first. Code was removed or got a new parameter, and other places still use the old form; or a key would leave this computer. A key
   that was ever pushed has to be changed, deleting the line is not enough.
3. `WEAKER`: each line needs a reason. An expected result that changed together with the code is right when the rule changed, and wrong when it was only
   adapted to what the program prints. If you made the change yourself and have no reason, undo it and correct the code.
4. `FORGOTTEN`: a test, a lock file, a setting in `.env.example`, a line in the documentation. For a new package look up whether the name is right.
5. `LEFT OVER`: remove it, or ask.
6. Then review what no program sees. Start with the files under `read these first`. Say in one sentence what the change is for, and ask of each part: is it
   needed for that? What happens with empty, very large and wrong input? What happens when it stops halfway?
7. Report the findings with file and line, the most serious first, each with what goes wrong for whom. Leave out matters of taste. If nothing is wrong, say
   so and say what you did not check.

## Limits

It does not run the code and does not know what the change is meant to do. Names that are put together while the program runs are not followed. In languages
without exact imports, such as Java or C#, removed functions are recognized by their name only.
