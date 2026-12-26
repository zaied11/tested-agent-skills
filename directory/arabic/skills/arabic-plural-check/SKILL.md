---
name: arabic-plural-check
description: 'Finds plural messages in Arabic .arb and JSON files that say the wrong thing for some numbers, such as "11 منتجات", and writes the missing forms. Use when reviewing an Arabic translation or when صيغ الجمع look wrong.'
---

# Arabic plural check

English has two plural forms, "1 item" and "5 items". Arabic has six, so a message translated form by form is wrong for most
numbers.

## Which form a number uses

| Form | Numbers | Pattern | Example |
|---|---|---|---|
| zero | 0 | negation and plural | لا توجد ملفات |
| one | 1 | singular | ملف واحد |
| two | 2 | dual, without a number | ملفان |
| few | 3 to 10, and every number that ends in 03 to 10 | number and plural | 5 ملفات |
| many | 11 to 99, and every number that ends in 11 to 99 | number and singular with tanween | 15 ملفًا |
| other | 100, 101, 102, 200, 1000, fractions | number and singular | 100 ملف |

## Steps

1. Find every plural message. In Flutter `.arb` and other ICU files they contain `plural,`. In i18next files the keys end in
   `_one`, `_other` and so on. Skip keys that start with `@`; those are notes for translators.
2. List the forms that each message has. The names `=0`, `=1` and `=2` stand for zero, one and two.
3. one, two, few and many are needed. A missing form falls back to `other`. Show the user what people really read then, for
   example `11 منتجات` instead of `11 منتجًا`.
4. Write the missing forms with the patterns above. In ICU:
   `{count, plural, zero{لا توجد ملفات} one{ملف واحد} two{ملفان} few{{count} ملفات} many{{count} ملفًا} other{{count} ملف}}`
5. Read the finished message aloud for 0, 1, 2, 5, 11 and 100. All six must be right.
6. Show the user the sentences you wrote, so that a person confirms them, and keep every placeholder exactly as it was.

After a verb or a preposition the dual ends in ـين: "تم حذف ملفين".

A feminine noun changes the words, not the forms: صورة واحدة، صورتان، 5 صور، 15 صورة، 100 صورة.

## Limits

This looks at plurals only, not at spelling, missing messages or punctuation.
