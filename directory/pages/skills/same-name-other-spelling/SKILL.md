---
name: same-name-other-spelling
description: "Brings two lists together when names are written differently: accents, order, titles, short forms, other alphabets, company forms. Says which pairs are sure, likely or open. Use for members and payments, guests and answers, customers or suppliers."
---

# Same name, other spelling

"Müller, Jörg", "Joerg Mueller" and "J. Müller GmbH": one person, or three? This page finds the pairs, and it says honestly which ones are only guesses.

## Steps

1. Ask which column both lists share. An email, a phone or a customer number is better than any name: use it first.
2. Bring both sides into one form, only for comparing. The lists themselves stay as they are.
   - small letters, no accents, no points, no double spaces
   - ü is equal to u and to ue; the same goes for ä, ö, ß, å and ø. More such pairs are in `references/names.md`
   - without titles and company forms: Dr, Prof, Mr, Mrs, Herr, Frau, Sra, GmbH, Ltd, Inc, SARL
   - the words in alphabetical order, so that "Silva, Ana" and "Ana Silva" are the same
   - of a phone number only the last nine digits: +49 170 1234567 and 0170 1234567 both end in 701234567
   - an email in small letters, otherwise unchanged
3. Pair the rows and give each pair a verdict:

   | After that | Verdict |
   |---|---|
   | the same email, phone or number | **sure**, even when the names differ |
   | exactly the same words | **sure**, if the name stands only once in each list |
   | one letter differs in a word of six letters or more | likely |
   | one side has an initial, a second first name or a second family name more | likely |
   | a known short form, or another way of writing from that list | likely |
   | only the family name is the same | **open**: brothers, father and son, a common name |
   | only the first name is the same | no pair |

4. Show the likely ones to the user, one by one, and let the user decide. Write down what was confirmed.
5. Look at the rest of both lists. A payment under the name of a wife, a mother or a company hides there.
6. Then report: who is in both, who is missing, what is open.

**With money:** do not book a payment by likeness alone. The amount or the reference must fit too. And nobody gets a reminder because of a guess.

## Example

Members, each owes 30.00:

| Member | Email |
|---|---|
| Jörg Müller | joerg@example.com |
| Ana María López Ruiz | ana@example.com |
| Yusuf Öztürk | yusuf@example.com |
| Bill Turner | bill@example.com |
| Karl Müller | karl@example.com |

Lines of the bank statement:

| Text | Amount |
|---|---|
| MUELLER JOERG MEMBERSHIP | 30.00 |
| LOPEZ ANA M. | 30.00 |
| OZTURK YUSUF | 20.00 |
| WILLIAM TURNER | 30.00 |
| H. MUELLER | 30.00 |

| Member | Found | Verdict |
|---|---|---|
| Jörg Müller | MUELLER JOERG, 30.00 | sure |
| Yusuf Öztürk | OZTURK YUSUF, 20.00 | sure, and 10.00 are missing |
| Ana María López Ruiz | LOPEZ ANA M., 30.00 | likely: initial, second family name left out |
| Bill Turner | WILLIAM TURNER, 30.00 | likely: Bill is short for William |
| Karl Müller | H. MUELLER, 30.00 | open: only the family name fits, and the initial does not |

Question to the user: "Do you know an H. Müller? It could be somebody who paid for Karl." Until then Karl has not paid, and he gets no reminder.

## Limits

This compares letters, not people. Two different people can have the same name. Before a decision that hurts somebody, take the date of birth or the address as
well, and only if the user has a right to that data.
