# Country by Country

For everyone who works, cooks, writes or pays across a border. The same cup, the same date and the same sheet of paper
mean something else one country further on, and some rules changed only recently. These skills give Claude tables for every
country and steps with checked examples, so that it looks things up instead of answering from memory.

## Skills

- **time-zones**: The right time in two places, with the clock changes of 2027 and 2028 and the countries with new rules
- **numbers-dates-money**: Reads 1.234, 03/04 and "billion" the way each country writes them
- **cooking-measures**: Cups, glasses, spoons, ovens, pans, eggs and flour from one kitchen to another
- **paper-and-photo-sizes**: A4 and Letter, photo prints, envelopes and cards, and whether a picture is large enough
- **bank-details**: What a payer abroad needs for each country, and what is wrong with a number
- **qr-code-content**: What the text of a QR code does before anyone opens, signs in or pays
- **subtitle-limits**: Subtitles that can be read in time, from English to Hindi and Japanese

## Try asking

- "We meet every Tuesday at 15:00 in London. When is that in Sydney, and in which weeks does it move?"
- "This invoice from Germany says 04.03.2027 and 1.234,50. What does that mean in the American way?"
- "Turn this recipe with cups and °F into grams and °C."
- "A customer in Canada wants to pay me. Which bank details do I need from my bank in India?"
- "The code on the parking machine says `https://...`. Is it safe?"

It works in the language you write in:

- «Convierte esta receta en tazas a gramos.»
- «Quelle heure est-il à Tokyo quand il est 9 h à Montréal ?»
- «ब्राज़ील के ग्राहक से भुगतान लेने के लिए कौन-सी बैंक जानकारी चाहिए?»
- «这张德国发票上的 1.234,50 是多少？»
- «ما الساعة في نيويورك عندما تكون العاشرة صباحًا في بغداد؟»

## بالعربية

سبع مهارات لمن يعمل أو يطبخ أو يكتب أو يدفع عبر الحدود: التوقيت بين أي بلدين مع مواعيد تغيير الساعة، وقراءة الأرقام والتواريخ كما يكتبها كل بلد،
وتحويل مقادير الوصفات، ومقاسات الورق والصور، والبيانات البنكية المطلوبة في كل بلد، وشرح محتوى رمز QR قبل فتحه أو الدفع به، وترجمة أفلام يمكن
قراءتها في وقتها.

## Install

- In Claude on the web: [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/country-by-country.zip), then
  [claude.ai/plugins](https://claude.ai/plugins), Add, Upload plugin.
- In Claude Code:

```
/plugin install country-by-country --marketplace zaied11/tested-agent-skills
```

## Privacy

The plugin is text: instructions, tables and examples. It runs nothing, stores nothing and sends nothing, and Claude reads
only what you give it for the task. [Privacy policy](https://github.com/zaied11/tested-agent-skills/blob/main/directory/world/PRIVACY.md),
also in Arabic.

## Good to know

- The time zone tables hold until the end of 2028. A government can change its clocks at short notice.
- A bank number that is written correctly can still belong to somebody else. Confirm a new account by calling a number you know.
- A QR code without a warning sign is not proof that it is honest.

## What "tested" means

Tested by the author. Most tables are written by a program from the time zone database, the Unicode CLDR data and the programs in
the repository, which have tests of their own. More tests follow only what is written on these pages and compare the results: the
offset for more than 100,000 moments in every time zone of the world, the number and date of every country, and thousands
of bank numbers. The weights of cups, the most common types of flour and the lists of what banks ask for were compared with
published lists by hand. Everything is in the [repository](https://github.com/zaied11/tested-agent-skills).

Something is wrong in your country? [Open an issue](https://github.com/zaied11/tested-agent-skills/issues/new) and leave out private
data. To report a security problem, write only that you found one, and you will get a private way to send the details.

## License

MIT. The table of numbers and dates comes from Unicode CLDR and stays under the
[Unicode license](https://github.com/zaied11/tested-agent-skills/blob/main/directory/world/skills/numbers-dates-money/references/unicode-license.txt). This is
independent work, not affiliated with Anthropic.
