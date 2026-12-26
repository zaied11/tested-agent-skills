---
name: amount-in-words
description: 'Writes amounts of money in words for checks, invoices and contracts, in Arabic with correct grammar and in English, for 21 currencies. Use for تفقيط المبالغ, كتابة المبلغ بالحروف, or "amount in words" on a check.'
---

# Amount in words

Arabic number words change with the size of the number and the gender of the currency, so they are easy to get wrong.
`scripts/amount_words.py` follows the rules exactly. Python 3.9+, no packages.

## Steps

1. Run `python scripts/amount_words.py 1250.500 --currency IQD`. It prints Arabic and English; `--lang ar` or `--lang en` prints
   one. Several amounts can be given at once.
2. Copy the result letter by letter. Do not "improve" it.
3. Put the digits next to the words on the document and check that both say the same. On a check the words usually count when
   they differ.
4. For code in an app, use the script as the reference and test your version against it with a few hundred random amounts.

`--currency none` writes a plain number. `python scripts/amount_words.py --list` shows the currencies.

## The rules it follows

- 3 to 10 take the plural (ثلاثة دنانير), 11 to 99 the singular with tanween (أحد عشر دينارًا), hundreds and thousands the plain
  singular (مئة دينار).
- Right before the currency the dual loses its nun and the tanween goes: ألفا دينار and عشرون ألف دينار, but ألفان وخمسمئة دينار
  and عشرون ألفًا وخمسمئة دينار.
- 101 and 1002 name the currency twice, as in ألف ليلة وليلة: مئة دينار ودينار واحد, ألف دينار وديناران.
- Numbers from 3 to 10 take the opposite gender: ثلاثة دنانير, but ثلاث ليرات.
