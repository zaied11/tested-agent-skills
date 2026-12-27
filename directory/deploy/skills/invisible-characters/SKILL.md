---
name: invisible-characters
description: "Finds out why two texts look the same and still differ: fixed and zero-width spaces, direction marks, letters of another alphabet. Gives formulas that show them and a table of what to do. Use for lookups, passwords or code that fail for no visible reason."
---

# Invisible characters

A table finds nothing although the name is there. A password is refused although it is right. Often one of the two texts holds a sign that nobody can see. You
cannot see it either when you read the text, so let a formula or an editor show it.

## Steps

1. Ask what fails: a lookup in a table, a password, a search, a comparison in code.
2. Count. In Excel, Google Sheets and LibreOffice `=LEN(A1)` gives the number of signs. Compare it with the number that can be seen, and with the other text.
3. Show the signs as numbers. One of them: `=UNICODE(MID(A1,1,1))`, then with 2, 3 and so on. All at once in Excel 365:
   `=TEXTJOIN(" ",TRUE,UNICODE(MID(A1,SEQUENCE(LEN(A1)),1)))`. In many countries the parts of a formula are separated by `;` and not by `,`.
4. Look up every number that is not a letter, digit or normal space (32) in `references/signs.md`. It says what the sign is, whether it is harmless, and what to
   put in its place.
5. Clean a copy, never the only original. `=SUBSTITUTE(A1,UNICHAR(160)," ")` turns the fixed space into a normal one, `=SUBSTITUTE(A1,UNICHAR(8203),"")` takes
   the zero-width space out. `TRIM` and `CLEAN` do neither.
6. In code look at the file in an editor that marks such signs, such as VS Code. In Word the ¶ button shows a fixed space as a small circle.
7. A sign marked **danger** in code or in an address from a stranger: do not use it before it is explained. Such signs can show other code than the one that
   works, or an address that only looks like the right one.

## Where they belong

Leave these alone: joiners inside emoji and in Persian, Urdu and Indian languages, the zero-width space in Thai, Lao, Burmese and Khmer, the wide space of
Japanese and Chinese, the fixed space in front of French signs and between a number and its unit, and direction marks next to Arabic or Hebrew letters.

## Example

A lookup does not find `Müller GmbH`. `=LEN` gives 12 in one table and 11 in the other. The numbers in the first table:

`77 252 108 108 101 114 160 71 109 98 72 8203`

- 160 stands where the space should be, 32. It is a fixed space, copied from a web page.
- 8203 at the end is a zero-width space.

The formula for a clean column: `=SUBSTITUTE(SUBSTITUTE(A1,UNICHAR(160)," "),UNICHAR(8203),"")`. Now both have 11 signs, and the lookup finds the name.

## Limits

The table holds the signs that cause most trouble, not all of Unicode. Two texts can also differ in a visible way that is easy to miss: capital letters, `ß` and
`ss`, or an accent that is written as a sign of its own.
