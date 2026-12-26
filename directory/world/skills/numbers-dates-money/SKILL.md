---
name: numbers-dates-money
description: "Reads and writes numbers, dates, prices and years the way each country does, so that 1.234, 03/04 or a billion is not misread. Use for an invoice, table or contract from another country, or a text for readers abroad."
---

# Numbers, dates and money

The same characters mean different things: `1.234` is one thousand two hundred thirty-four in Berlin and a little more than
one in London, and `03/04/2027` is 3 April in most countries and 4 March in the United States.

## Read a number

1. Change digits of other scripts to 0-9 with `references/digits-and-calendars.md`.
2. A space, an apostrophe (`1'234'567`) or the Arabic sign `٬` only groups digits. The Arabic sign `٫` is the decimal sign.
3. Both a point and a comma: the one that stands last is the decimal sign.
4. The same sign two times or more: it only groups digits.
5. One sign, one time:
   - one, two, or more than three digits after it: decimal sign
   - three digits after it and nothing or 0 before it: decimal sign
   - three digits after it otherwise: both readings are possible. Look for another amount in the same document that
     settles it, then for the country in `references/countries.md`. Say which reading you took and why. If a payment
     depends on it, ask.

| Written | Value | Why |
|---|---|---|
| 1.234.567 | 1234567 | the same sign twice |
| 1.234,50 | 1234.50 | the comma stands last |
| 1,234.50 | 1234.50 | the point stands last |
| 12,34,567.89 | 1234567.89 | India groups by two after the first three |
| 1 234,5 | 1234.5 | a space groups |
| 0,125 | 0.125 | 0 before the sign |
| ١٬٢٥٠٫٧٥ | 1250.75 | Arabic digits and signs |
| १२,५०० | open | three digits after one sign: 12500 in India |
| 12.500 | open | 12500 in Germany, 12.5 in Kuwait, where money has three decimals |

## Read a date

1. The year stands first: year, month, day.
2. One of the first two numbers is above 12: that one is the day.
3. Otherwise look for another date in the same document that settles it, then for the country in
   `references/countries.md`. `31/12/2027` there means day first, `12/31/2027` month first.
4. Still open: name both readings and ask.
5. A year such as 2570, 116 or 1405 belongs to another calendar: see `references/digits-and-calendars.md`.

In contracts, tickets and messages between countries write the month as a word: 4 March 2027.

## Write for readers of a country

- Copy the pattern of the country in `references/countries.md`: signs, spaces, order of the date.
- The digit after the currency is the usual number of decimals: none for JPY or CLP, three for KWD.
- Words for large numbers do not match. A billion in English is a thousand millions, but `un billón` in Spanish and
  `eine Billion` in German are a million millions. Short forms are worse: 10 mil is ten thousand in Mexico and ten
  million in Prague. Translate both with `references/large-numbers.md`, never by sound.

## Limits

Countries, banks and companies have habits of their own, and people abroad often write the American way. What the document
shows counts more than the table. The table shows how something is written, not what it is worth.
