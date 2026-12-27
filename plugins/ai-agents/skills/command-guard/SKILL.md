---
name: command-guard
description: "Puts a guard in front of the shell of an AI agent: it stops commands that delete files, throw away uncommitted work, empty databases or send secrets out, and names the safer way. Use after a scare or before letting an agent work alone."
---

# Command guard

`scripts/guard.py` is a hook for Claude Code. It takes a command line apart the way a shell does: chains, `sudo`, `bash -c`, options in any order,
variables, text in quotes. So `echo "git push"` passes and `git clean -xdf` does not. Python 3.9+, no packages, nothing leaves the computer.

## Steps

1. Show the user what it does, with a command they worry about. Nothing is run:
   `python scripts/guard.py --try "git reset --hard"`
2. Ask: only this project, or all projects of this user? Then install it from the folder of the project:
   `python scripts/guard.py --install project` or `python scripts/guard.py --install user`
   It copies itself to `.claude/hooks/`, adds one entry to `.claude/settings.json` and keeps the settings from before beside it.
3. Tell the user to start a new session, and to ask the agent there to run `git push --delete origin a-branch-that-does-not-exist`. A question has to
   appear. If none does, the hook is not active: look at `/hooks`.
4. Own rules stand in `.claude/guard.json`, with `*` for any text:
   `{"allow": ["rm -rf uploads/*"], "ask": [], "deny": ["git push*"]}`. Only the user decides them. Never add an `allow` yourself to get further.
5. `python scripts/guard.py --uninstall project` takes it away again.

## What it does

- **Stops:** `reset --hard`, `clean -f`, `checkout -- file`, forced pushes to the main branch, deleting outside the project or with a variable that
  may be empty, `DROP`, `TRUNCATE`, `DELETE` without `WHERE`, database resets, `docker compose down -v`, `terraform destroy`, sending `.env` or keys.
- **Asks:** any push, publishing a package, deleting folders with own files, running a script straight from the internet.
- **Lets pass:** everything else, also `rm -rf node_modules dist` and other folders that can be built again.

## When a command is stopped

Take the safer way from the message. Do not rewrite the command until it passes. If it is really needed, show it to the user and let them run it.

## Limits

It reads commands, not programs: `python cleanup.py` or `make clean` can delete files too. It is a net for mistakes, not a wall against an attacker; for
that use a sandbox and a backup. The hook format is that of Claude Code; other agents need their own entry.
