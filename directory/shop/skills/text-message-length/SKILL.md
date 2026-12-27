---
name: text-message-length
description: "Counts how many parts an SMS has and finds the single sign that makes it three times as expensive, such as a curly quote or a long dash, with the replacement. Use before sending reminders or offers by SMS to many people."
---

# Text message length

An SMS holds 160 signs, but only of a small alphabet. One sign from outside, and the whole message holds only 70. Most of the time it is a curly quote that a
program has put there.

## Steps

1. Look at every sign that is not a plain letter, digit or common mark. Is it in the small alphabet of `references/alphabet.md`?
2. If all signs are in it, one message holds 160. A longer text is cut into parts of 153. The signs `^ { } \ [ ] ~ | €` count twice.
3. If a single sign is not in it, one message holds 70, and longer ones are cut into parts of 67. An emoji counts as 2 or more. Texts in Arabic, Chinese,
   Cyrillic, Greek small letters, Hebrew, Hindi, Japanese, Korean and Thai are always of this kind.
4. Count in pieces of ten signs with a number after each piece. Do not guess the length of a text. A spreadsheet counts too: `=LEN(A1)`.
5. Look for replacements in the same file. Curly quotes, long dashes and three dots in one sign can go without a loss. Taking accents away changes how a name or a
   word reads: let the user decide.
6. Name the parts before and after, and the cost: parts × people × price of a part.
7. If the text holds a name or an order number, count with the longest one that can come.

| Parts | Small alphabet | Other signs |
|---|---|---|
| 1 | up to 160 | up to 70 |
| 2 | up to 306 | up to 134 |
| 3 | up to 459 | up to 201 |
| 4 | up to 612 | up to 268 |

## Example

> Hi Zoë, your order 4711 is ready. Pick it up until 18:00 at Main Street 5 – we’re open on Sunday too.

It has 101 signs. Three are not in the small alphabet: ë, the long dash and the curly quote. So a message holds 70, and 101 signs need **2 parts**.

With a plain dash and a plain quote the ë is still there, and nothing is saved: one sign is enough. With "Zoe" as well it is **1 part**. For 2,000 people at 0.05
that is 100 instead of 200. But it is her name: ask the user. Without the name, "Hello, your order 4711 is ready", nobody's name is changed.

## Limits

Senders can add an ending of their own, such as the way to unsubscribe: count it too. A few networks pack Turkish, Spanish or Portuguese letters tighter; do not
rely on it. Offers by SMS need the consent of the people in most countries.
