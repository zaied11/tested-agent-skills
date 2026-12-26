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
- **zatca-qr-reader**: What is inside a Saudi invoice QR code

## Try asking

- "Write 1,250,000 Iraqi dinars in Arabic words for a check."
- "What is the Gregorian date of 1 Ramadan 1448, and when is Eid?"
- "Clean the punctuation in this Arabic text, but do not change any word."
- "Check app_ar.arb. Do the plural messages work for 2, 5 and 11?"

## بالعربية

ست مهارات للكتابة والعمل بالعربية: تفقيط المبالغ لإحدى وعشرين عملة، وتحويل التاريخ الهجري والميلادي، وتنظيف علامات الترقيم، وفحص
صيغ الجمع في ترجمة التطبيقات، وبحث لا تضيع نتائجه بسبب الهمزة، وقراءة رمز الفاتورة السعودية. اطلب بكلماتك العادية:

- «اكتب مبلغ 1,250,000 دينار عراقي بالحروف للشيك.»
- «ما التاريخ الهجري اليوم؟»
- «نظّف علامات الترقيم والمسافات في هذا النص.»

## What it runs, sends and stores

- The plugin is text: instructions, tables and examples. It contains no programs, hooks or servers.
- The search skill shows a short function, as text, for you to put in your own project.
- It sends nothing, and nothing is collected.
- For a long list of amounts, or to decode an invoice code, Claude may write a few lines of code of its own and run them,
  if your app allows that.

## Good to know

- Read an amount once more before you sign or print it.
- Hijri dates follow the Umm al-Qura calendar. Countries that wait for the moon to be seen can differ by a day.
- A readable invoice code does not prove that an invoice is genuine.

## What "tested" means

Tested by the author. The tables and examples are written by programs that have tests of their own. One more test follows
the written rules, reading the words from these pages, and compares the results: the same text for more than 50,000
amounts, and the same date for every day from December 1945 to November 2077. Everything is in the
[repository](https://github.com/zaied11/tested-agent-skills).

Something is wrong? [Open an issue](https://github.com/zaied11/tested-agent-skills/issues/new) and leave out private data. To report a
security problem, write only that you found one, and you will get a private way to send the details.

## License

MIT. The Hijri tables come from hijridate, MIT license. This is independent work, not affiliated with Anthropic.
