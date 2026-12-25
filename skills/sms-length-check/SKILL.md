---
name: sms-length-check
description: "Counts how many SMS parts a text really costs, shows the character that makes it expensive and a cheaper wording, in any language. Use before sending bulk SMS, for Arabic messages, or لحساب تكلفة الرسائل النصية."
---

# SMS length check

One curly quote can turn a 160-character SMS into three parts. `scripts/sms_length.py` counts the parts the way networks
do. Python 3.9+, no packages.

## Steps

1. Run `python scripts/sms_length.py "text"`, or give it a text file. For a campaign add the provider's price per part and
   the number of people: `--price 0.05 --people 2000`.
2. If plain characters would save a part, the script prints the exact replacements. Offer the cheaper text.
3. If the text is just over a limit, shorten it by the number of characters the script names, and run it again.

A text in Arabic, Russian, Chinese or with emoji always has 70 characters per message (67 in longer ones), so shortening
is the only way to save.

## Limits

Placeholders such as `{name}` grow when they are filled: test with the longest real name. Providers can add their own
ending, such as an opt-out line; include it.
