---
name: env-file-check
description: "Compares .env with .env.example and with the settings the code really reads: missing, unused, empty or placeholder values, and secrets tracked by git. Use when an app fails on another computer, or لفحص ملفات env."
---

# Env file check

`scripts/env_check.py` finds the setting that is missing before the app does. It prints names only, never values. Python 3.9+,
no packages.

## Steps

1. Run `python scripts/env_check.py .` in the project folder.
2. Fix in this order: secrets tracked by git, names the code needs that are missing, placeholders that were never replaced,
   then names nobody uses.
3. When a name is missing from `.env.example`, add it there with a harmless sample value and a short comment.
4. If a real secret was ever committed, removing the file is not enough: tell the user to create a new key at the provider,
   because the old one stays in the history.

Never open `.env` to show its content, and never copy a value into the chat, a log or a commit.

## Limits

It recognizes the usual ways to read settings in JavaScript, TypeScript, Python, Dart, Go, PHP, Ruby, Java, C#, Rust, shell
and Docker Compose. Names that the code puts together at run time are not found.
