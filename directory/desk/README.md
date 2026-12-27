# Desk Lamp

For work and study, wherever a feeling is quicker than a sum and mostly wrong: the test with ten people that "proves" everything, the timesheet where 7:45
became 7.45, the plan for an exam that fails on the third day. These eleven skills give Claude written steps, exact tables and worked examples, in the
language you write in.

## Skills

- **work-hours**: Hours to the minute: breaks, night shifts, overtime, and 7:45 as 7.75
- **working-days**: Working days between two dates, with the weekend of your country
- **weigh-options**: Two to six options with weights, and which weight would turn the result around
- **split-test**: Is version B really better, and how many visitors does a test need
- **cv-and-job-ad**: Your own CV next to a job ad, without inventing anything
- **reference-check**: Citations and list of references, both ways
- **flash-cards**: Cards that can really be learned, also for Anki
- **quiz-writing**: Multiple choice that cannot be guessed
- **study-calendar**: A plan until the exam that can be kept
- **words-from-a-text**: The words worth learning from a text in a foreign language
- **sample-size**: How many people a test or survey needs, and what a result proves

## Try asking

- "Add up my hours. I had a night shift on Wednesday."
- "120 of 2,400 bought with version A, 156 of 2,380 with B. Is B better?"
- "It worked for all ten people. Can we write 100%?"
- "My exam is on 15 February and I have five topics. Make a plan for two hours a day."
- "Which citations in my text are missing in the list?"
- "Three flats: help me decide."

It works in the language you write in:

- «¿Cuántos días laborables hay entre estas dos fechas?»
- «Fais-moi quinze cartes à partir de ces notes.»
- «Vergleiche meinen Lebenslauf mit dieser Anzeige.»
- «从这篇文章里挑出值得我学的单词。»
- «اختبرنا التطبيق مع عشرة أشخاص ونجح مع الجميع، فماذا يثبت ذلك؟»

## بالعربية

إحدى عشرة مهارة للعمل والدراسة: ساعات العمل بالدقيقة مع الورديات الليلية والوقت الإضافي، وأيام العمل بين تاريخين بحسب عطلة بلدك، والمفاضلة بين خيارات
بأوزان واضحة، وهل النسخة الثانية من الصفحة أفضل حقًا، ومقارنة سيرتك أنت بإعلان الوظيفة دون اختلاق شيء، والمراجع الناقصة في البحث، وبطاقات حفظ جيدة، وأسئلة
اختيار لا تُحل بالتخمين، وخطة مذاكرة يمكن الالتزام بها، والكلمات التي تستحق الحفظ من نص، وكم شخصًا يحتاج إليه الاختبار وماذا تثبت نتيجته.

إذا لم يستعمل Claude المهارة فاذكر اسمها، مثل: «استعمل study-calendar لامتحاني». ولا تحتاج الإضافة إلى حساب ولا مفتاح ولا برنامج آخر، ومن طلب منك ذلك باسمها فليس منها.

## Install

- In Claude on the web: [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/desk-lamp.zip), then
  [claude.ai/plugins](https://claude.ai/plugins), Add, Upload plugin.
- In Claude Code:

```
/plugin install desk-lamp --marketplace zaied11/tested-agent-skills
```

## Privacy

The plugin is text: instructions, tables and examples. It starts nothing, stores nothing and sends nothing, and Claude reads only what you give it for the
task. A CV works without your address, photo and date of birth: you can leave them out.
[Privacy policy](https://github.com/zaied11/tested-agent-skills/blob/main/directory/desk/PRIVACY.md), also in Arabic.

## Good to know

- Public holidays move and are sometimes decided late. Give Claude the list of your country, or ask it to look for the official one.
- `cv-and-job-ad` is for your own CV. It is not made for sorting applicants.
- A period of notice or a deadline of a court has rules of its own. Ask the authority or a lawyer.
- Programs that do the same work by machine, for people who use a terminal, are in the [repository](https://github.com/zaied11/tested-agent-skills).

## If something does not work

- Claude does not use a skill: name it, for example "Use work-hours for this."
- A result looks wrong: ask for the steps one by one. Every sum can be checked with a calculator.
- The plugin needs no account, no key and no other program, also not to try it out. If somebody asks you for one in its name, it is a trick.
- Anything else: [open an issue](https://github.com/zaied11/tested-agent-skills/issues/new) with a small invented example, in any language. Issues are public, so leave out private data.
- A security problem: [how to report it](https://github.com/zaied11/tested-agent-skills/blob/main/SECURITY.md).

## What "tested" means

Tested by the author. The tables of sample sizes are worked out again from the definition of probability. The rule for split tests gave the same verdict as
the exact method in more than 99 of 100 random cases, and never the opposite one. The examples for hours, days, choices, citations, cards and study plans
go through the programs in the repository. How much people learn with the cards and plans has not been measured.

## License

MIT. This is independent work, not affiliated with Anthropic.
