---
name: iban-check
description: "Checks whether IBANs are well formed (country, length, check digits) for one number or a whole customer list, offline. Use before saving or paying to an IBAN, for import errors, or للتحقق من رقم الآيبان."
---

# IBAN check

`scripts/iban.py` tests IBANs on this machine and sends nothing anywhere. It knows every country in the official registry
and marks the others. Python 3.9+, no packages.

## Steps

1. One number: `python scripts/iban.py "DE89 3704 0044 0532 0130 00"`.
2. A list: `python scripts/iban.py customers.csv --column iban`. Only the first four and last two characters are printed.
3. Give the reason the script prints. If a character is wrong, the user must read the number again from the source.

Never repair a number yourself, even when the mistake looks obvious: a repaired number can belong to a stranger.

## Limits

Well formed does not mean that the account exists or whose it is. When an invoice or email brings a new IBAN, confirm it
by calling a number you already knew; changed bank details are a common fraud.
