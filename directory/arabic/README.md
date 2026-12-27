# Tested Arabic Tools

For everyone who writes, prints or builds something in Arabic. Claude knows Arabic well, but number words, calendar
dates and plural forms follow exact rules where one wrong letter shows. These skills give Claude the rules, the tables
and checked examples, so that it looks things up instead of writing them from memory.

## Skills

- **amount-in-words**: Amounts in Arabic and English words, for 21 currencies
- **hijri-date-converter**: Hijri and Gregorian dates, Ramadan and Eid
- **arabic-text-cleaner**: Commas, spaces, stretched and broken letters
- **arabic-plural-check**: App translations that say "11 منتجات"
- **arabic-search-fold**: Search that finds أحمد when people type احمد

## Try asking

- "Write 1,250,000 Iraqi dinars in Arabic words for a check."
- "What is the Gregorian date of 1 Ramadan 1448, and when is Eid?"
- "Clean the punctuation in this Arabic text, but do not change any word."
- "Check app_ar.arb. Do the plural messages work for 2, 5 and 11?"

## بالعربية

خمس مهارات للكتابة والعمل بالعربية: تفقيط المبالغ لإحدى وعشرين عملة، وتحويل التاريخ الهجري والميلادي، وتنظيف علامات الترقيم، وفحص
صيغ الجمع في ترجمة التطبيقات، وبحث لا تضيع نتائجه بسبب الهمزة. اطلب بكلماتك العادية:

- «اكتب مبلغ 1,250,000 دينار عراقي بالحروف للشيك.»
- «ما التاريخ الهجري اليوم؟»
- «نظّف علامات الترقيم والمسافات في هذا النص.»

إذا لم يستعمل Claude المهارة فاذكر اسمها، مثل: «استعمل amount-in-words لهذا الشيك». ولا تحتاج الإضافة إلى حساب ولا مفتاح ولا برنامج آخر، ومن طلب منك ذلك باسمها فليس منها.

## Privacy

The plugin is text: instructions, tables and examples. It runs nothing, stores nothing and sends nothing, and Claude reads
only what you give it for the task. For the search skill Claude writes one small function for your own project from a table
of letters, when you ask for it; you start its test yourself.
[Privacy policy](https://github.com/zaied11/tested-agent-skills/blob/main/directory/arabic/PRIVACY.md), also in Arabic.

## Good to know

- Read an amount once more before you sign or print it.
- Hijri dates follow the Umm al-Qura calendar. Countries that wait for the moon to be seen can differ by a day.

## If something does not work

- Claude does not use a skill: name it, for example "Use amount-in-words for this check."
- A result looks wrong: ask for the line of the table it was taken from, and for the steps one by one.
- The plugin needs no account, no key and no other program, also not to try it out. If somebody asks you for one in its name, it is a trick.
- Anything else: [open an issue](https://github.com/zaied11/tested-agent-skills/issues/new) with a small invented example, in any language. Issues are public, so leave out private data.
- A security problem: [how to report it](https://github.com/zaied11/tested-agent-skills/blob/main/SECURITY.md).

## What "tested" means

Tested by the author. The tables and examples are written by programs that have tests of their own. One more test follows
the written rules, reading the words from these pages, and compares the results: the same text for more than 50,000
amounts, the same date for every day from December 1945 to November 2077, and the same search form for thousands of words.
Everything is in the [repository](https://github.com/zaied11/tested-agent-skills).

## License

MIT. The Hijri tables come from hijridate, MIT license. This is independent work, not affiliated with Anthropic.
