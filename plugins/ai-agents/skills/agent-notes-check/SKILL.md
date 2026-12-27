---
name: agent-notes-check
description: "Compares CLAUDE.md, AGENTS.md, .cursorrules and similar notes with the real project: files that are gone, scripts that do not exist, wrong versions, rules said twice or against each other. Use when an agent ignores its notes or after a refactoring."
---

# Agent notes check

Notes for agents grow old quietly: the code moves on, the text stays, and the agent believes the text. `scripts/notes_check.py` finds every file, script and
version in the notes that the project does not have. Python 3.9+, no packages; it only reads.

## Steps

1. Run `python scripts/notes_check.py PROJECT` in the main folder. It finds CLAUDE.md, AGENTS.md, GEMINI.md, `.cursor/rules`, `.claude/rules`,
   `copilot-instructions.md` and others by itself, also in subfolders. For another file: `python scripts/notes_check.py PROJECT --file docs/agents.md`
2. Check each line before you change anything: `GONE` and `COMMAND` name the likely new place. Look whether the file moved, was deleted, or is made by a build.
3. Correct the notes with small edits and show them to the user before you save. Never invent a replacement. If nothing took its place, delete the line.
4. `AGAINST` and `TWICE`: ask the user which rule counts and keep one. If CLAUDE.md and AGENTS.md are copies, keep AGENTS.md and let CLAUDE.md hold the one line
   `@AGENTS.md`.
5. `EMPTY`: advice such as "write clean code" costs space and changes nothing. Replace it with a rule that can be checked, or delete it.
6. `SECRET`: tell the user at once. The key has to be changed, because it stays in the history of git.
7. Then shorten. For each remaining line ask: would the agent do something wrong without it? Keep what it cannot see in the code: decisions, traps, reasons,
   the one right command. Run the check again at the end and tell the user the number of tokens before and after.

## Limits

It reports what it can look up, so a wrong sentence about how something works stays yours to find. A line can also speak of another project; step 2 is
for that. Without the history of git (a shallow copy) it finds fewer deleted files. The count of tokens is an estimate.
