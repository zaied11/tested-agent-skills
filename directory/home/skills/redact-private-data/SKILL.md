---
name: redact-private-data
description: "Replaces names, addresses, numbers and other private details in a text with labels such as [NAME_1], so that it can be shown to others and still makes sense. The same person always gets the same label. Use before a letter or a chat is passed on."
---

# Redact private data

Black bars make a text useless. Labels keep the sense: everybody sees that the same person comes back three times, and nobody learns who it is.

## Steps

1. Before the text is pasted: tell the user that whatever stands in this conversation has already been read here. If it must not leave the computer at all, the
   user has to replace the names in an editor with Find and Replace first.
2. Ask who will read the new text, and which names, companies and places have to go. For a doctor's letter to an insurance other things matter than for a post in a
   forum.
3. Read the text from start to end and mark everything in the table. Then read it a second time for stories that point to one person: "the only dentist in our
   village".
4. Give every value a label with a number: `[NAME_1]`, `[NAME_2]`, `[PHONE_1]`. The same person gets the same label everywhere, also when only the family name is
   used or the name has another ending.
5. Change nothing else, not even mistakes in spelling.
6. Go through the new text line by line and look for what is left: initials, a name in an email address, a number in a file name, a signature.
7. Answer with the new text and the count for each kind. Do not repeat a hidden value, also not in a list of what was replaced.
8. If the values must come back later, the user keeps the original. Do not write a list of the labels with their values unless the user asks for it.

## What to look for

| Kind | Shape | Label |
|---|---|---|
| people | names, nicknames, initials, "my sister Ana" | `[NAME_1]` |
| addresses | street and number, postcode, a flat, a small place | `[ADDRESS_1]` |
| email, user names | anything around an @ | `[EMAIL_1]` |
| phone numbers | 7 to 15 digits, often with +, spaces or brackets | `[PHONE_1]` |
| bank accounts | two letters and 13 to 32 letters or digits (IBAN), or a long number | `[IBAN_1]` |
| cards | 13 to 19 digits, often in groups of four | `[CARD_1]` |
| dates of birth | a date beside "born" or an age | `[DATE_1]` |
| links | also the parts after a `?` can hold a name or a key | `[LINK_1]` |
| passwords and keys | a long mix of letters and digits | `[KEY_1]`, and tell the user to replace it |
| everything else that is unique | number plates, customer, policy and file numbers, the name of a school | `[NUMBER_1]` |

Personal numbers have a shape of their own in each country:

| Country | Shape |
|---|---|
| United States | 3 digits, 2 digits, 4 digits |
| Brazil | 3, 3, 3 digits with points, then a dash and 2 digits |
| China | 18 signs: 17 digits, then a digit or X; the birthday stands in the middle |
| Korea | 6 digits, a dash, 7 digits |
| India | 3 groups of 4 digits, or 5 letters, 4 digits, 1 letter |
| Spain | 8 digits and a letter |
| Italy | 16 letters and digits that begin with 6 letters |
| United Kingdom | 2 letters, 6 digits, 1 letter |
| Mexico | 18 letters and digits that begin with 4 letters |
| France | 13 digits and 2 more, beginning with 1 or 2 |

## Example

> Dear Ms Silva, your order 4711 is paid. Maria Silva can call Omar Haddad or write to him. Omar Haddad also needs the date of birth of Maria Silva.

Here the name is written in two ways for the same person:

> Dear Ms [NAME_1], your order [NUMBER_1] is paid. [NAME_1] can call [NAME_2] or write to him. [NAME_2] also needs the date of birth of [NAME_1].

"2 people, 1 number. The date of birth is only mentioned, not given, so it can stay."

## Limits

This lowers the risk and does not make a text anonymous. Who knows the story can still guess the people. A PDF or a picture cannot be redacted with a black box
alone: the text below it can often still be copied.
