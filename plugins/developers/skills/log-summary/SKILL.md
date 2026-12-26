---
name: log-summary
description: "Condenses a huge log file into its few repeating messages with counts, first and last time, and what is new since a deploy. Use when something broke and the log of a server, app or container is too long to read."
---

# Log summary

`scripts/log_summary.py` groups lines that differ only in numbers, times or IDs. It reads files of any size on this machine.
Python 3.9+, no packages.

## Steps

1. Run `python scripts/log_summary.py app.log`. Errors and warnings come first. Several files at once, compressed `.gz` files
   and logs with one JSON object a line (Docker, journald, pino, structlog) work too.
2. If the user knows when the trouble began, add `--since "2026-12-26 14:00"` in the time zone of the log, which is often UTC
   and not the user's own. Messages that never appeared before that time are marked NEW; start with them.
3. Look at the first new error, not the most frequent one: the frequent ones are often consequences.
4. Read the lines around it: `python scripts/log_summary.py app.log --around "text of the message"`.
5. Say what the log shows and what is only your guess, and name the next check that would confirm it.

Logs can contain names, emails and tokens. Quote the shortened message, not whole lines, and do not send the file anywhere.

## Limits

Times are recognized in the common forms (`2026-12-26 14:03:11`, `26/Dec/2026:14:03:11`, `Dec 26 14:03:11`). A stack trace is
counted with its first line.
