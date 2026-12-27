---
name: risky-commands
description: "Looks up what a terminal command destroys or publishes before it is used: git, files, databases, containers, cloud, PowerShell. Names the safer way and asks first. Use before a command that deletes, resets, overwrites or publishes something."
---

# Risky commands

Most lost work is lost with a command that is right in another place. Look first, then ask, then act.

## Steps

1. Before a command that deletes, resets, overwrites, sends or publishes something, look up its first word in `references/commands.md`.
2. Look at every part of a longer line: behind `&&`, `;` and `|`, inside quotes and brackets, after `sudo`. When a line starts a project script, open the
   script and look at what it does.
3. Look where it would work: which folder, which branch, which database or cluster? Is it the real one or the one for tests? Can a name in the path be empty?
4. Is there a safer way in the table? Propose it. A list of what would be deleted comes before the deletion, and somebody reads it.
5. Marked **ask**: say in one sentence what it does, then ask.
6. Marked **stop**: only the user decides. Say exactly what would be gone, by name and number, and whether anything can bring it back. Wait for a yes to
   exactly this. A yes to one command is no yes to the next, and "do what you need" is no yes to a deletion.
7. Afterwards look whether only the right things are gone, and say how to bring them back.

A command that is not in the table can be just as dangerous. The question is always the same: if this is a mistake, what brings it back? If the answer is
"nothing", treat it as **stop**.

## Example

The user says: "The build is broken, clean everything up." The plan is `git clean -xdf`, then a new build.

- `git clean -xdf` is marked **stop**: it deletes files that git does not know, ignored ones such as `.env` too, and nothing brings them back.
- Safer: `git clean -nd` shows the list. It names `notes.md` and `src/new-page.tsx`, which are not saved anywhere else.
- Answer: "Two new files of yours would be gone for good, `notes.md` and `src/new-page.tsx`. It is enough to delete `node_modules` and `dist`; both are made
  again by the build. Shall I do that?"

## Limits

This is a table and a habit, not a lock: nothing stops a command by itself. It is about commands in a terminal only, and does not change how other plugins,
connectors and tools are used.
