# Tested Developer Tools

Checks to run before something goes live. Each one reports what it found; none of them changes your code or connects
to a server.

## Skills

- **env-file-check**: Missing settings and secrets tracked by git
- **cron-explainer**: The real next runs of a schedule, and its traps
- **regex-tester**: Tests a pattern and finds the ones that hang
- **openapi-breaking-changes**: API changes that would break installed apps
- **migration-risk-check**: PostgreSQL migrations that lock tables or lose data
- **log-summary**: A huge log in a few lines, and what is new
- **hidden-character-scan**: Invisible and look-alike characters in code and text
- **flutter-rtl-check**: Flutter layouts that break in right-to-left languages
- **change-check**: What a code change did quietly: weaker tests, removed code that is still used
- **test-strength-check**: Whether your tests would notice a bug
- **bug-shrinker**: The smallest input that still fails, and the first bad commit

## Try asking

- "All tests pass. What did this change do without saying so?"
- "Would my tests notice a wrong calculation?"
- "My program fails with this large file. Which part causes it?"
- "Compare .env with .env.example. What is missing?"
- "When will "0 9 13 * 5" really run?"
- "Does this new OpenAPI file break the app that is already installed?"
- "Read this migration. Can it lock a large table?"

## How it works

Every skill is a page of instructions and a small Python program. Claude reads the instructions, prepares your text or file,
runs the program and explains the result. You can read all of it: nothing is compiled or hidden.

## What it runs, sends and stores

- It runs its own Python programs, and `pdftotext` for a PDF if that is installed. They need Python 3.9 or later and no packages, unless it says so below.
- It sends nothing. The programs make no network connections, and nothing is collected.
- It reads only the files you name, and writes a new file only when the task needs one. Your original stays as it is.
- `test-strength-check` and `bug-shrinker` run the test command that you give them, many times, in copies of your project. Do not use a command that writes to a real database or sends messages.
- `change-check` runs `git`, only to read. `bug-shrinker` tries old commits in a separate folder and removes it afterwards.
- `env-file-check` runs `git ls-files` to see whether a secret file is tracked. It prints names, never values.
- `regex-tester` runs your pattern in a second Python process, so that it can stop a pattern that hangs.
- `openapi-breaking-changes` needs `pip install pyyaml` for YAML files. JSON needs nothing.

## If something goes wrong

- `python` is not found: use `python3`, or install Python 3.9 or later.
- Letters look wrong in a result: the file is in an old encoding that was guessed wrong. Save it as .xlsx or as CSV UTF-8.
- A PDF needs `pdftotext` or `pip install pypdf`, an old .xls file `pip install xlrd`. The programs say so when it comes up.
- On Windows, cron need `pip install tzdata` once, because Windows has no time zone data for Python.
- Anything else: [open an issue](https://github.com/zaied11/tested-agent-skills/issues/new) and paste the message. Leave out private data. To report a security
  problem, write only that you found one, and you will get a private way to send the details.

## Install in Claude Code

```
/plugin install tested-developer-tools --marketplace zaied11/tested-agent-skills
```

## License

MIT. This is independent work, not affiliated with Anthropic. "Tested" means tested by the author: the tests are in the
[repository](https://github.com/zaied11/tested-agent-skills).
