# Tested Arabic Tools

For everyone who writes, prints or builds something in Arabic. Claude knows Arabic well, but number words, calendar
dates and plural forms follow exact rules where one wrong letter shows. These skills let small programs apply the
rules.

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

## How it works

Every skill is a page of instructions and a small Python program. Claude reads the instructions, prepares your text or file,
runs the program and explains the result. You can read all of it: nothing is compiled or hidden.

## What it runs, sends and stores

- It runs its own Python programs, and `pdftotext` for a PDF if that is installed. They need Python 3.9 or later and no packages.
- It sends nothing. The programs make no network connections, and nothing is collected.
- It reads only the files you name, and writes a new file only when the task needs one. Your original stays as it is.

## Good to know

- Hijri dates follow the Umm al-Qura calendar. Countries that wait for the moon to be seen can differ by a day.

## If something goes wrong

- `python` is not found: use `python3`, or install Python 3.9 or later.
- Letters look wrong in a result: the file is in an old encoding that was guessed wrong. Save it as .xlsx or as CSV UTF-8.
- A PDF needs `pdftotext` or `pip install pypdf`, an old .xls file `pip install xlrd`. The programs say so when it comes up.
- Anything else: [open an issue](https://github.com/zaied11/tested-agent-skills/issues/new) and paste the message. Leave out private data. To report a security
  problem, write only that you found one, and you will get a private way to send the details.

## Install in Claude Code

```
/plugin install tested-arabic-tools --marketplace zaied11/tested-agent-skills
```

## License

MIT. The Hijri table comes from hijridate, MIT license. This is independent work, not affiliated with Anthropic. "Tested" means tested by the author: the tests are in the
[repository](https://github.com/zaied11/tested-agent-skills).
