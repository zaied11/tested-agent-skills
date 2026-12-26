---
name: amount-in-words
description: 'Writes amounts of money in words for checks, invoices and contracts, in Arabic with correct grammar and in English, for 21 currencies. Use for تفقيط المبالغ, كتابة المبلغ بالحروف, or "amount in words" on a check.'
---

# Amount in words

Arabic number words change with the size of the number and the gender of the currency, so they are easy to get wrong. Build
them from the tables here and check them against the examples. Do not write them from memory.

## Steps

1. Look up the currency in `references/currencies.md`: its four forms, its gender, and how many small units it has.
2. Separate the small units. 1,250.5 Iraqi dinars are 1,250 dinars and 500 fils, because a dinar has 1,000 fils.
   Leave out a part that is zero; the amount 0 itself is صفر دينار عراقي.
3. Cut the whole number into groups of three digits from the right: units, thousands, millions, billions.
4. Write each group with the tables below, the largest group first, and inside a group hundreds, ones, tens: مئة وخمسة وعشرون.
   Join all parts with و, attached to the word after it.
5. Add the currency in the form that the last two digits ask for.
6. Write the small units in the same way and join them with و.
7. For a check, put فقط before the text and لا غير after it.
8. Read your words back into digits, group by group. Then find the example in `references/examples.md` with the same ending
   and compare the grammar. If anything differs, build the words again.

Give the words exactly as built, next to the digits. On a check the words usually count when the two differ.

For more than about five amounts, write a short function from these tables, run it on every line of
`references/examples.md`, and use it only when all lines match.

## Number words

| Number | Counting a masculine word | Counting a feminine word |
|---|---|---|
| 1, 2 | واحد، اثنان | واحدة، اثنتان |
| 3 to 6 | ثلاثة، أربعة، خمسة، ستة | ثلاث، أربع، خمس، ست |
| 7 to 10 | سبعة، ثمانية، تسعة، عشرة | سبع، ثماني، تسع، عشر |
| 11, 12 | أحد عشر، اثنا عشر | إحدى عشرة، اثنتا عشرة |
| 13 to 19 | ثلاثة عشر … تسعة عشر | ثلاث عشرة … تسع عشرة |
| 21, 22 | واحد وعشرون، اثنان وعشرون | إحدى وعشرون، اثنتان وعشرون |
| 23 to 29 | ثلاثة وعشرون … تسعة وعشرون | ثلاث وعشرون … تسع وعشرون |
| only 28, 38 … 98 | ثمانية وعشرون | ثمانٍ وعشرون |

- Tens: عشرون، ثلاثون، أربعون، خمسون، ستون، سبعون، ثمانون، تسعون
- Hundreds: مئة، مئتان، ثلاثمئة، أربعمئة، خمسمئة، ستمئة، سبعمئة، ثمانمئة، تسعمئة

Thousand, million, billion and trillion are masculine words that are counted themselves:

| 1 | 2 | 3 to 10 | 11 to 99 | 100, 200, 300 |
|---|---|---|---|---|
| ألف | ألفان | ثلاثة آلاف | عشرون ألفًا | مئة ألف، مئتا ألف، ثلاثمئة ألف |
| مليون | مليونان | ثلاثة ملايين | عشرون مليونًا | مئة مليون، مئتا مليون |
| مليار | ملياران | ثلاثة مليارات | عشرون مليارًا | مئة مليار، مئتا مليار |
| تريليون | تريليونان | ثلاثة تريليونات | عشرون تريليونًا | مئة تريليون، مئتا تريليون |

101,000 is مئة ألف وألف and 102,000 is مئة ألف وألفان.

## The currency after the number

Go by the last two digits of the whole number:

| Last two digits | Form | Example |
|---|---|---|
| 00 | singular | مئة دينار عراقي |
| 03 to 10 | plural, with the adjective in the feminine singular | ثلاثة دنانير عراقية |
| 11 to 99 | singular with tanween | أحد عشر دينارًا عراقيًا |
| 01 and 02, above 100 | name the currency twice | مئة دينار عراقي ودينار عراقي واحد |

The amounts 1 and 2 have no number in front: دينار عراقي واحد، ديناران عراقيان.

Right before the currency two endings disappear:

- the nun of the dual: مئتا دينار، ألفا دينار، مليونا دينار, but مئتان وخمسون دينارًا
- the tanween: عشرون ألف دينار, but عشرون ألفًا وخمسمئة دينار

## English

Write "One thousand two hundred fifty Iraqi dinars and five hundred fils only": a capital first letter, no "and" inside a
number, a hyphen from twenty-one to ninety-nine, "only" at the end.
