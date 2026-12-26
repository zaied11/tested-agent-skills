---
name: iban-check
description: "Checks whether bank numbers are well formed, one or a whole customer list, offline: IBANs of all countries, US routing numbers, CLABE, CBU, IFSC, BIC. Use before saving or paying to an account, or for import errors."
---

# IBAN and bank number check

`scripts/iban.py` tests bank numbers on this machine and sends nothing anywhere. It knows the IBANs of every country in
the official registry. Python 3.9+, no packages.

## Steps

1. One number: `python scripts/iban.py "DE89 3704 0044 0532 0130 00"`.
2. A list from Excel, OpenDocument or CSV: `python scripts/iban.py customers.csv --out checked.xlsx`. It finds the column by
   itself (or `--column Konto`), prints only the first four and last two characters of each number, and writes a copy of the
   list with the result in every row.
3. Give the reason the script prints. If a character is wrong, the user must read the number again from the source.

Never repair a number yourself, even when the mistake looks obvious: a repaired number can belong to a stranger.

For countries without IBANs it also tests, by the length and form of the number:

| Number | Country | What can be found |
|---|---|---|
| routing number, 9 digits | USA | a wrong digit |
| CLABE, 18 digits | Mexico | a wrong digit |
| CBU or CVU, 22 digits | Argentina | a wrong digit |
| IFSC, 11 characters | India | a wrong form only |
| BIC or SWIFT code, 8 or 11 characters | everywhere | a wrong form or country only |

Other account numbers, such as those of Australia, Canada, China, Japan or the United Kingdom without its IBAN, have no
check digit that every bank uses. Say that nothing but the length can be checked there.

## Limits

Well formed does not mean that the account exists or whose it is. When an invoice or email brings a new account, confirm
it by calling a number you already knew; changed bank details are a common fraud.
