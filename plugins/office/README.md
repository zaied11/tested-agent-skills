# Tested Office Tools

For work with dates, decisions and numbers that other people will rely on. Claude asks the right questions first, and
a small program does the counting.

## Skills

- **meeting-time-finder**: Meeting times that suit people in several countries
- **workday-calculator**: Working days with the weekend and holidays of any country
- **decision-matrix**: Compares options and shows how solid the winner is
- **cv-job-match**: What a job ad asks for and your CV does not show yet
- **ab-test-judge**: Whether an A/B test really has a winner

## Try asking

- "Find a time for São Paulo, Mumbai and New York next Wednesday, 45 minutes."
- "What date is 10 working days after 4 January in Japan, with its public holidays?"
- "Compare my CV with this job ad. What is missing?"
- "Version A had 120 buyers from 2,400 visitors, B had 156 from 2,380. Is B better?"

## How it works

Every skill is a page of instructions and a small Python program. Claude reads the instructions, prepares your text or file,
runs the program and explains the result. You can read all of it: nothing is compiled or hidden.

## What it runs, sends and stores

- It runs its own Python programs. They need Python 3.9 or later and no packages, unless it says so below.
- It sends nothing. The programs make no network connections, and nothing is collected.
- It reads only the files you name, and writes a new file only when the task needs one. Your original stays as it is.
- `cv-job-match` needs a word splitter for three languages that do not separate words: `pip install jieba` for Chinese, `janome` for Japanese, `pythainlp` for Thai.

## Good to know

- For legal deadlines, confirm the counting rule in the contract or law.
- The CV skill never adds a skill or date that you did not confirm.

## If something goes wrong

- `python` is not found: use `python3`, or install Python 3.9 or later.
- "The file is not UTF-8 text": save it again as UTF-8. In Excel choose CSV UTF-8.
- On Windows, meeting times need `pip install tzdata` once, because Windows has no time zone data for Python.
- Anything else: [open an issue](https://github.com/zaied11/tested-agent-skills/issues/new) and paste the message. Leave out private data. To report a security
  problem, write only that you found one, and you will get a private way to send the details.

## Install in Claude Code

```
/plugin install tested-office-tools --marketplace zaied11/tested-agent-skills
```

## License

MIT. This is independent work, not affiliated with Anthropic. "Tested" means tested by the author: the tests are in the
[repository](https://github.com/zaied11/tested-agent-skills).
