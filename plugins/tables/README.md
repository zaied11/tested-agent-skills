# Tested Table Tools

For files that have to be right before they go somewhere else, from any country and in any language. The programs look
at every row, cell and link, and Claude explains what they found.

## Skills

- **csv-doctor**: Finds what is broken in a CSV or Excel table and writes a clean copy
- **csv-compare**: Exactly what changed between two versions of a table, Excel or CSV
- **list-matcher**: Two lists brought together although names are written differently
- **doc-link-check**: Broken links, headings and images in Markdown files

## Try asking

- "Here is the list of members and here the bank statement. Who has not paid yet?"
- "This CSV file fails to import. What is wrong with it?"
- "The letters in this export look like signs. Repair it."
- "What changed between last month's price list and this one?"
- "Check the links in my docs folder before I publish it."

## How it works

Every skill is a page of instructions and a small Python program. Claude reads the instructions, prepares your text or file,
runs the program and explains the result. You can read all of it: nothing is compiled or hidden.

## What it runs, sends and stores

- It runs its own Python programs, and `pdftotext` for a PDF if that is installed. They need Python 3.9 or later and no packages.
- It sends nothing. The programs make no network connections, and nothing is collected.
- It reads only the files you name, and writes a new file only when the task needs one. Your original stays as it is.

## Good to know

- The original file is never changed. A clean copy gets its own name.

## If something goes wrong

- `python` is not found: use `python3`, or install Python 3.9 or later.
- Letters look wrong in a result: the file is in an old encoding that was guessed wrong. Save it as .xlsx or as CSV UTF-8.
- A PDF needs `pdftotext` or `pip install pypdf`, an old .xls file `pip install xlrd`. The programs say so when it comes up.
- Anything else: [open an issue](https://github.com/zaied11/tested-agent-skills/issues/new) and paste the message. Leave out private data. To report a security
  problem, write only that you found one, and you will get a private way to send the details.

## Install in Claude Code

```
/plugin install tested-table-tools --marketplace zaied11/tested-agent-skills
```

## License

MIT. This is independent work, not affiliated with Anthropic. "Tested" means tested by the author: the tests are in the
[repository](https://github.com/zaied11/tested-agent-skills).
