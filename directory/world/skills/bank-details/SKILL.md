---
name: bank-details
description: "Says which bank details a payer needs for an account in each country (IBAN, routing number, sort code, BSB, IFSC, CLABE) and finds missing or wrong characters. Use before you send an invoice, pay abroad or save a new account."
---

# Bank details by country

## Which details are needed

1. Ask in which country the account is, not where the person lives.
2. Is the country in `references/iban-by-country.md`? Then the payer needs the name of the account holder and the IBAN. From
   outside the euro payment area also the BIC (SWIFT code) of the bank.
3. Otherwise take the line of the country in `references/other-countries.md`. From abroad the BIC and the name and town of
   the bank come on top of it. A payer in the same country often uses a shorter form, also in countries with an IBAN: see
   the end of that page.
4. Give a list with the names the bank of the payer uses, ready to be filled in, in the language of the reader.

Nobody needs a card number, a PIN, a password or a code from a text message to pay someone. If a form or a message asks for
one of them, warn the user.

## Check a number

1. Take out spaces and hyphens. Compare the length and the place of letters and digits with the form of the country. Count in
   groups of four.
2. Check digits of an IBAN: put the first four characters at the end, turn letters into numbers (A = 10, B = 11 to Z = 35),
   and divide by 97. The rest must be 1. If you have a tool that calculates, use it. By hand go piece by piece, as in
   the example.
3. Say what is wrong and where: "one digit is missing", "a letter O stands where only digits can stand".
4. Never repair a number, even when the mistake looks obvious. A repaired number can belong to a stranger. The user reads it
   again from the source or asks the receiver.

Example, `DE89 3704 0044 0532 0130 00`: Germany needs 22 characters, and there are 22. With the first four at the end and
D = 13, E = 14 the number is 370400440532013000131489. Nine digits first, then the rest in front of the next seven:

- 370400440 leaves 23
- 23 and 5320130 give 235320130, which leaves 70
- 70 and 0013148 give 700013148, which leaves 38
- 38 and 9 give 389, which leaves 1: the number is well formed

Numbers with a check digit of their own:

- **Routing number, United States:** multiply the nine digits by 3, 7, 1, 3, 7, 1, 3, 7, 1 and add. The sum must end in 0. For
  021000021 it is 30.
- **CLABE, Mexico:** the same with 18 digits, but add only the last digit of each product.

## Limits

Well formed does not mean that the account exists or whose it is. When a letter or an email brings a new account for a
payer who has paid before, call a number you already knew: changed bank details are a common fraud. This skill sends no
money and does not advise on fees or taxes.
