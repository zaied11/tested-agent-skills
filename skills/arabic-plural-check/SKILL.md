---
name: arabic-plural-check
description: 'Finds plural messages in Arabic .arb and JSON files that say the wrong thing for some numbers, such as "11 منتجات". Use when reviewing an Arabic translation or when صيغ الجمع look wrong.'
---

# Arabic plural check

English has two plural forms, "1 item" and "5 items". Arabic has six, so a message translated form by form is wrong for
most numbers. `scripts/arabic_plural_check.py` finds those messages. It needs Python 3.9+ and nothing else.

## Steps

1. Run `python scripts/arabic_plural_check.py PATH`, where PATH is the Arabic file or its folder.
2. Show the user one or two of the "people read" lines, then the total.
3. Write the missing forms with this pattern:

   | Form | Numbers | Pattern | Example |
   |---|---|---|---|
   | zero | 0 | negation + plural | لا توجد ملفات |
   | one | 1 | singular | ملف واحد |
   | two | 2 | dual, no number | ملفان |
   | few | 3-10 | number + plural | 5 ملفات |
   | many | 11-99 | number + singular with tanween | 15 ملفًا |
   | other | 100, 1000, fractions | number + singular | 100 ملف |

   In a Flutter .arb file:
   `{count, plural, zero{لا توجد ملفات} one{ملف واحد} two{ملفان} few{{count} ملفات} many{{count} ملفًا} other{{count} ملف}}`
4. Run the check again, then show the user the sentences you wrote so a person confirms them.

After a verb or a preposition the dual ends in ـين: "تم حذف ملفين".

## Limits

It looks at plurals only, not at spelling, missing messages, placeholders or punctuation.
