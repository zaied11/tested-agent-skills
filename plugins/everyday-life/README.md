# Tested Everyday Tools

For the small sums and chores of daily life. Claude reads your list, statement or recipe and a small program does the
part that has to be exact, down to the last cent.

## Skills

- **shared-expenses-settler**: Who pays whom after a trip, with the fewest transfers
- **recurring-charges-finder**: Subscriptions and repeating charges in a bank statement
- **loan-planner**: Payments, total interest, and the true rate behind a flat rate
- **recipe-scaler**: More servings or another pan, in amounts a kitchen can measure
- **calendar-file-maker**: Turns a list of dates into a file for any calendar
- **photo-privacy-cleaner**: Removes the location and other hidden data from photos
- **duplicate-file-finder**: Identical files under different names, and the space they waste
- **private-data-redactor**: Hides names, numbers and emails before you share a text, and can put them back

## Try asking

- "Here is what everyone paid on the trip. Who owes whom?"
- "Look through this bank statement and list everything I pay every month."
- "Compare these two loan offers. Which one is really cheaper?"
- "Remove the location from these photos before I post them."

## How it works

Every skill is a page of instructions and a small Python program. Claude reads the instructions, prepares your text or file,
runs the program and explains the result. You can read all of it: nothing is compiled or hidden.

## What it runs, sends and stores

- It runs its own Python programs. They need Python 3.9 or later and no packages.
- It sends nothing. The programs make no network connections, and nothing is collected.
- It reads only the files you name, and writes a new file only when the task needs one. Your original stays as it is.
- `private-data-redactor` can save a file with the hidden values, only when you ask for it, so that they can be put back later. That file stays where you save it.

## Good to know

- The results are calculations, not financial advice. The decision is yours.

## If something goes wrong

- `python` is not found: use `python3`, or install Python 3.9 or later.
- "The file is not UTF-8 text": save it again as UTF-8. In Excel choose CSV UTF-8.
- On Windows, calendar files need `pip install tzdata` once, because Windows has no time zone data for Python.
- Anything else: [open an issue](https://github.com/zaied11/tested-agent-skills/issues/new) and paste the message. Leave out private data. To report a security
  problem, write only that you found one, and you will get a private way to send the details.

## Install in Claude Code

```
/plugin install tested-everyday-tools --marketplace zaied11/tested-agent-skills
```

## License

MIT. This is independent work, not affiliated with Anthropic. "Tested" means tested by the author: the tests are in the
[repository](https://github.com/zaied11/tested-agent-skills).
