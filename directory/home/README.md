# Home Ledger

For everybody who keeps a household going. Small things cost money and peace because nobody has time to look at them: a subscription that went up quietly,
a loan with a friendly name, a trip that three people paid for each other, a photo that shows where you live. These eight skills give Claude written steps,
exact tables and worked examples, and every sum comes with its check.

## Skills

- **where-money-goes**: The lines of a bank statement in a few clear groups, added up with a check
- **hidden-subscriptions**: What is charged again and again, for a whole year, and what went up quietly
- **who-owes-whom**: Who pays whom after a trip or in a shared flat, with the fewest transfers
- **loan-costs**: What a loan really costs, and the true rate behind a flat rate
- **calendar-files**: A timetable or a list of dates as a calendar file for phone and computer
- **photo-traces**: What a photo gives away about you before you post it
- **redact-private-data**: A text that others may see, with labels in place of names and numbers
- **double-files**: A safe plan for a folder full of copies

## Try asking

- "Here are three months of my statement. What do I pay for without noticing?"
- "Ana paid the hotel, I paid the car, and Chen did not eat with us. Who owes whom?"
- "10,000 at 8% for three or for five years: what is the difference?"
- "Put my course into my calendar, every Tuesday at 18:30 until June."
- "May I post this photo of my new flat?"

It works in the language you write in:

- «¿Cuánto pago al año en suscripciones?»
- «Qui doit combien à qui après nos vacances ?»
- «Was kostet mich dieser Kredit wirklich?»
- «把这些日期做成可以导入手机的日历文件。»
- «ما الذي تكشفه هذه الصورة عني قبل أن أنشرها؟»

## بالعربية

ثماني مهارات لكل بيت: أين يذهب المال كل شهر مع تأكيد المجموع، وما يُخصم مرة بعد مرة دون أن تنتبه وكم يبلغ في السنة، ومن يدفع لمن بعد رحلة أو في سكن مشترك
بأقل عدد من التحويلات، وكم يكلّف القرض فعلًا وما السعر الحقيقي وراء النسبة الثابتة، وملف تقويم من جدول دروس أو مواعيد، وما تكشفه الصورة عنك قبل نشرها، ونص
تستطيع إظهاره لغيرك بلا أسماء ولا أرقام خاصة، وخطة آمنة لمجلد مليء بالنسخ المكررة.

إذا لم يستعمل Claude المهارة فاذكر اسمها، مثل: «استعمل who-owes-whom لحساب رحلتنا». ولا تحتاج الإضافة إلى حساب ولا مفتاح ولا برنامج آخر، ومن طلب منك ذلك باسمها فليس منها.

## Install

- In Claude on the web: [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/home-ledger.zip), then
  [claude.ai/plugins](https://claude.ai/plugins), Add, Upload plugin.
- In Claude Code:

```
/plugin install home-ledger --marketplace zaied11/tested-agent-skills
```

## Privacy

The plugin is text: instructions, tables and examples. It starts nothing, stores nothing and sends nothing, and Claude reads only what you give it for the
task. It connects to no bank and looks into no folder. Leave out account numbers before you paste a statement: the skills do not need them.
[Privacy policy](https://github.com/zaied11/tested-agent-skills/blob/main/directory/home/PRIVACY.md), also in Arabic.

## Good to know

- `loan-costs` gives numbers and not advice. Whether a loan fits you, a free debt advice office or a consumer organization can say.
- A label in place of a name is not always enough: who knows the story may still know the person. Read the text once with the eyes of a neighbor.
- Delete double files only when a second copy lies somewhere else.
- Programs that do the same work by machine, for people who use a terminal, are in the [repository](https://github.com/zaied11/tested-agent-skills).

## If something does not work

- Claude does not use a skill: name it, for example "Use where-money-goes for this."
- A sum looks wrong: ask for the steps one by one, and check them with a calculator.
- The plugin needs no account, no key and no other program, also not to try it out. If somebody asks you for one in its name, it is a trick.
- Anything else: [open an issue](https://github.com/zaied11/tested-agent-skills/issues/new) with a small invented example, in any language. Issues are public, so leave out private data.
- A security problem: [how to report it](https://github.com/zaied11/tested-agent-skills/blob/main/SECURITY.md).

## What "tested" means

Tested by the author. The payments and true rates in the tables are worked out a second time with another formula. The examples for shared costs,
subscriptions and spending go through the programs in the repository, and a test compares every number. The dates of the repeats in calendar files were
compared with a well-known library.

## License

MIT. This is independent work, not affiliated with Anthropic.
