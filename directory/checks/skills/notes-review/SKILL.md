---
name: notes-review
description: "Compares the notes for AI agents, such as CLAUDE.md, AGENTS.md or Cursor rules, with the project: files that are gone, commands that changed, rules that contradict each other, empty advice. Use when an agent follows old instructions."
---

# Notes review

Notes for agents grow old quietly: the code moves on, the text stays, and the agent believes the text. Look up every line that can be looked up.

## Steps

1. Find all notes: CLAUDE.md, AGENTS.md, GEMINI.md, `.cursor/rules`, `.claude/rules`, `.github/copilot-instructions.md`, `.windsurfrules`, in the main folder and
   in the folders below it.
2. Go through each file line by line and look up what it names:

| The line names | Look it up |
|---|---|
| a file or folder | is it there, with exactly this spelling? If not, search for its last part: did it move? |
| a command such as `npm test` or `make lint` | is it in package.json, the Makefile, pyproject.toml or the like? |
| a version | does the lock file, `.nvmrc` or the build say the same? |
| a function, a class, a setting | search the project for the name |
| a link to another note | is it there, and does it say the same? |

3. Look for pairs that contradict each other, in one file and between files: tabs and spaces, two package managers, two test commands, "always" and "never"
   about the same thing. Ask the user which one counts.
4. Mark advice that changes nothing, such as "write clean code" or "be careful". Propose a rule that can be checked, or to take it out.
5. A key or password in the notes: tell the user at once, without writing it again. It has to be changed, because it stays in the history of the project.
6. Show the user a table: file and line, what it says, what is true now, your proposal. Never invent a replacement. If nothing took its place, propose to
   take the line out.
7. Propose what can go. Ask of each remaining line: would the agent do something wrong without it? What cannot be seen in the code stays: decisions, traps,
   reasons, the one right command.
8. Change nothing yourself. Notes steer the agent in later conversations, so the user decides about each line and saves it.

If two files say the same, propose to keep one, for example AGENTS.md, and to let CLAUDE.md hold the single line `@AGENTS.md`.

## Example

| Place | The notes say | True now | Proposal |
|---|---|---|---|
| CLAUDE.md:12 | tests are in `tests/unit` | the folder is `test/unit` since March | correct the path |
| CLAUDE.md:15 | begin with `yarn start` | package-lock.json is there, yarn.lock is not | `npm start` |
| CLAUDE.md:31 | Node 18 | `.nvmrc` says 22 | 22, or leave the line out: the file says it already |
| AGENTS.md:8 | never use default exports | CLAUDE.md:20 asks for them | ask the user |
| CLAUDE.md:40 | write good code | | take it out |

## Limits

A wrong sentence about how something works cannot be found by looking up names; read those with the code open. A line can also speak of another project.
