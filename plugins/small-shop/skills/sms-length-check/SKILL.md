---
name: sms-length-check
description: "Counts how many SMS parts a text really costs in any language and script, shows the characters that make it expensive and a cheaper wording. Use before sending bulk SMS, reminders or codes."
---

# SMS length check

One curly quote can turn a 160-character SMS into three parts. `scripts/sms_length.py` counts the parts the way networks
do. Python 3.9+, no packages.

## Steps

1. Run `python scripts/sms_length.py "text"`, or give it a text file. For a campaign add the provider's price per part and
   the number of people: `--price 0.05 --people 2000`.
2. With names or order numbers in the text give the list of customers too:
   `python scripts/sms_length.py message.txt --table customers.csv --price 0.05 --out messages.xlsx`. Each `{name}` takes the
   column with that name. It counts every message, names the rows that need more parts and the rows with a missing value.
3. If plain characters would save a part, the script prints the exact replacements. Curly quotes and long dashes can go
   without a loss. Dropping accents (Czech, Polish, Portuguese, Vietnamese) or writing Greek in capitals changes how the
   text reads, so let the user decide.
4. If the text is just over a limit, shorten it by the number of characters the script names, and run it again.

A text in Arabic, Chinese, Cyrillic, Hebrew, Hindi, Japanese, Korean, Thai or with emoji always has 70 characters per
message (67 in longer ones), so shortening is the only way to save.

## Limits

Without `--table`, a place such as `{name}` counts as written: test with the longest real name. Providers can add their own
ending, such as an opt-out line; include it. A few networks can pack Turkish, Spanish, Portuguese or Indian letters
tighter; the script counts without that, because most providers do not offer it.
