# Shop Counter

For people who sell something, alone or with a few helpers, in any country. The sums of a shop are small, they are done in a hurry, and a mistake costs
real money: a discount that eats the whole profit, an invoice with swapped digits, an SMS that costs three times as much because of one sign. These eight
skills show every step, so that you can check it with a calculator.

## Skills

- **break-even**: How much has to be sold each day, and what a discount really costs
- **invoice-writing**: A complete invoice, quote or receipt, with the right words in 35 languages
- **invoice-sums**: Finds the first wrong number in an invoice and its likely reason
- **price-changes**: A new price list with clean rounding, also for currencies without small coins
- **when-to-reorder**: When to order again and how much, with a reserve that is worked out and not guessed
- **shift-rota**: A fair week for a small team, with rest and an honest list of open shifts
- **text-message-length**: How many parts an SMS has, and the one sign that makes it expensive
- **letters-from-a-list**: The same letter to many people without a mixed-up name, with greetings in 16 languages

## Try asking

- "I sell a mug for 25, it costs me 14, and the rent is 1,200. How many a day?"
- "Write an invoice in Turkish for 12 hours at 45, with 20% tax."
- "Is this bill right? The total looks too high."
- "Raise all prices by 8% and round them to 0.05."
- "Make a week for four people. Dara cannot come before noon."

It works in the language you write in:

- «Si hago un 20 % de descuento, ¿cuántas unidades más tengo que vender?»
- «Quand dois-je recommander ce produit ?»
- «Schreib eine Rechnung auf Polnisch für zwei Stunden Arbeit.»
- «हर हफ़्ते 21 बिकते हैं, सामान दो हफ़्ते में आता है। दोबारा कब मँगाऊँ?»
- «اكتب فاتورة بالعربية والإنجليزية لثلاثة أصناف.»

## بالعربية

ثماني مهارات لمن يبيع وحده أو مع عدد قليل من المساعدين في أي بلد: كم يجب أن يبيع في اليوم ليغطي مصاريفه وكم يكلّفه الخصم فعلًا، وفاتورة أو عرض سعر أو إيصال
بالكلمات الصحيحة في 35 لغة، وأول رقم خاطئ في فاتورة وسببه المرجح، وقائمة أسعار جديدة بتقريب نظيف، ومتى يعيد الطلب وكم يطلب، وجدول مناوبات عادل، والحرف
الواحد الذي يضاعف سعر الرسالة القصيرة، ورسالة واحدة لأسماء كثيرة دون خلط.

إذا لم يستعمل Claude المهارة فاذكر اسمها، مثل: «استعمل break-even مع هذه الأرقام». ولا تحتاج الإضافة إلى حساب ولا مفتاح ولا برنامج آخر، ومن طلب منك ذلك باسمها فليس منها.

## Install

- In Claude on the web: [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/shop-counter.zip), then
  [claude.ai/plugins](https://claude.ai/plugins), Add, Upload plugin.
- In Claude Code:

```
/plugin install shop-counter --marketplace zaied11/tested-agent-skills
```

## Privacy

The plugin is text: instructions, tables and examples. It starts nothing, stores nothing and sends nothing, and Claude reads only what you give it for the
task. It connects to no bank, no till and no phone: what Claude writes, you check and send yourself.
[Privacy policy](https://github.com/zaied11/tested-agent-skills/blob/main/directory/shop/PRIVACY.md), also in Arabic.

## Good to know

- What an invoice has to show, and which tax applies, is settled by the law of your country. Ask an accountant once, then keep the pattern.
- The reserve in `when-to-reorder` assumes that the next weeks are like the last ones. Before a holiday or a season take the numbers of the year before.
- The rules for rest and working hours differ from country to country. The rota shows the hours, and you compare them with the law.
- Programs that do the same work by machine, for people who use a terminal, are in the [repository](https://github.com/zaied11/tested-agent-skills).

## If something does not work

- Claude does not use a skill: name it, for example "Use break-even for this."
- A sum looks wrong: ask for the steps one by one, and check them with a calculator.
- The plugin needs no account, no key and no other program, also not to try it out. If somebody asks you for one in its name, it is a trick.
- Anything else: [open an issue](https://github.com/zaied11/tested-agent-skills/issues/new) with a small invented example, in any language. Issues are public, so leave out private data.
- A security problem: [how to report it](https://github.com/zaied11/tested-agent-skills/blob/main/SECURITY.md).

## What "tested" means

Tested by the author. The margins, discounts, reserves, invoice totals and SMS parts are worked out again by the programs in the repository, and a test
compares every number of the tables and examples. The words in 35 languages are the ones of the program that writes invoices. People who speak these
languages have not checked all of them, so let a customer from the country look at your first invoice.

## License

MIT. This is independent work, not affiliated with Anthropic.
