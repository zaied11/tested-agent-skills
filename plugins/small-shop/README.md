# Tested Shop Tools

For owners of small shops who work with lists and spreadsheets, in any currency and number format. Give Claude a CSV
file or type the numbers, and a small program does the arithmetic while Claude explains it.

## Skills

- **break-even-planner**: How much you must sell, and what a discount really costs
- **invoice-math-check**: Names the exact line where an invoice goes wrong
- **price-list-updater**: Changes a whole price list, with clean rounding
- **reorder-planner**: What to order, when and how much
- **shift-planner**: A fair rota that respects days off
- **sms-length-check**: How many messages one SMS is really billed as, in any script
- **iban-check**: Finds mistyped IBANs and other bank numbers before you pay

## Try asking

- "I pay 1,200 a month in rent and earn 11 on each sale. How many sales do I need a day?"
- "Check this invoice with 9% CGST and 9% SGST. Does the total add up?"
- "Raise all shoe prices by 8% and let them end in .99."
- "Plan the shifts for January for these five people. We are closed on Sunday."

## How it works

Every skill is a page of instructions and a small Python program. Claude reads the instructions, prepares your text or file,
runs the program and explains the result. You can read all of it: nothing is compiled or hidden.

## What it runs, sends and stores

- It runs its own Python programs. They need Python 3.9 or later and no packages.
- It sends nothing. The programs make no network connections, and nothing is collected.
- It reads only the files you name, and writes a new file only when the task needs one. Your original stays as it is.

## Good to know

- The results are calculations, not financial, tax or legal advice.
- A well-formed bank number does not prove whose account it is. Confirm new bank details by phone.

## If something goes wrong

- `python` is not found: use `python3`, or install Python 3.9 or later.
- "The file is not UTF-8 text": save it again as UTF-8. In Excel choose CSV UTF-8.
- Anything else: [open an issue](https://github.com/zaied11/tested-agent-skills/issues/new) and paste the message. Leave out private data. To report a security
  problem, write only that you found one, and you will get a private way to send the details.

## Install in Claude Code

```
/plugin install tested-shop-tools --marketplace zaied11/tested-agent-skills
```

## License

MIT. The IBAN table comes from schwifty, MIT license. This is independent work, not affiliated with Anthropic. "Tested" means tested by the author: the tests are in the
[repository](https://github.com/zaied11/tested-agent-skills).
