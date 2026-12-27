# Tested Agent Tools

For everyone who lets an AI agent do real work. Agents are fast and sure of themselves, also when they are wrong.
These skills check from outside: what a skill can do, what a command would delete, whether a number stands in the
source, and whether the notes for the agent are still true.

## Skills

- **skill-safety-check**: What a skill can do to your computer, read before you install it
- **command-guard**: Stops commands that delete work, and names the safer way
- **source-tracer**: Every number and quotation of a text, looked up in its sources
- **plan-interview**: The questions a plan leaves open, and the answers kept in a file
- **agent-notes-check**: CLAUDE.md and AGENTS.md compared with the real project
- **skill-doctor**: Why a skill does not load or never starts

## Try asking

- "I found this skill on GitHub. What could it do to my computer?"
- "Keep Claude from deleting my work or publishing without asking me."
- "Are all numbers in this report in the three files it was written from?"
- "I want to open a small coffee shop. Ask me everything I have to decide."
- "Is anything in my CLAUDE.md out of date?"
- "I wrote a skill, but Claude never uses it. Why?"

## How it works

Every skill is a page of instructions and a small Python program. Claude reads the instructions, prepares your text or file,
runs the program and explains the result. You can read all of it: nothing is compiled or hidden.

## What it runs, sends and stores

- It runs its own Python programs, and `pdftotext` for a PDF if that is installed. They need Python 3.9 or later and no packages.
- It sends nothing. The programs make no network connections, and nothing is collected.
- It reads only the files you name, and writes a new file only when the task needs one. Your original stays as it is.
- `command-guard` copies itself to `.claude/hooks` and adds one entry to `.claude/settings.json`, only when you ask for it. One command removes both.
- `agent-notes-check` runs `git`, only to read. `skill-doctor` runs `node --check` and `bash -n`, which read a script without starting it.

## Good to know

- No check can prove that a skill or command is safe. These find what is written openly.
- `command-guard` is made for Claude Code. The other five work with every agent.

## If something goes wrong

- `python` is not found: use `python3`, or install Python 3.9 or later.
- Letters look wrong in a result: the file is in an old encoding that was guessed wrong. Save it as .xlsx or as CSV UTF-8.
- A PDF needs `pdftotext` or `pip install pypdf`, an old .xls file `pip install xlrd`. The programs say so when it comes up.
- Anything else: [open an issue](https://github.com/zaied11/tested-agent-skills/issues/new) and paste the message. Leave out private data. To report a security
  problem, write only that you found one, and you will get a private way to send the details.

## Install in Claude Code

```
/plugin install tested-agent-tools --marketplace zaied11/tested-agent-skills
```

## License

MIT. This is independent work, not affiliated with Anthropic. "Tested" means tested by the author: the tests are in the
[repository](https://github.com/zaied11/tested-agent-skills).
