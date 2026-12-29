# Second Look

For everyone who lets an AI do a piece of work. The first answer is often fluent and sometimes wrong, and a second opinion that only says "looks good"
does not help. These seven skills give Claude written steps, exact tables and worked examples for the second look. Every finding comes with its place, so that
you can check it yourself.

## Skills

- **source-check**: Every number, date and quotation of a text next to the words of its source
- **plan-questions**: The decisions of a plan in the right order, what they cost, and what falls when one changes
- **change-review**: What a code change did quietly: weaker tests, removed code that is still used, swallowed errors
- **test-gaps**: The mistakes that your tests would not notice
- **bug-halving**: Cuts the suspects of a bug in half until the smallest case is left
- **page-review**: Contrast, keyboard, phones, right-to-left languages and signs of a template in the code of a web page
- **skill-review**: Why a skill is never used, or refused by an upload

## Try asking

- "Compare every number in this report with the two PDFs."
- "I want to open a small coffee bar with 20,000. Ask me what I have forgotten."
- "Look at my change before I commit it. Did it weaken anything?"
- "All tests pass, but I do not trust them. Which mistakes would they miss?"
- "Can people read gray-500 text on gray-100?"

It works in the language you write in:

- «Compara cada cifra de este informe con las fuentes.»
- «Quels bugs mes tests ne verraient-ils pas ?»
- «इस योजना में मैं क्या भूल गया हूँ? एक-एक करके पूछो।»
- «这次修改有没有削弱任何东西？»
- «قارن كل رقم في هذا التقرير بمصدره.»

## بالعربية

سبع مهارات لمن يترك الذكاء الاصطناعي ينجز له عملًا ثم يريد نظرة ثانية: مقارنة كل رقم واقتباس بمصدره، وأسئلة الخطة بترتيبها وما يسقط منها عند تغيير جواب، وما
أضعفه تعديل الكود بصمت، والأخطاء التي لا تلاحظها الاختبارات، وحصر سبب الخطأ بالتنصيف، وفحص صفحة الويب، والمهارة التي لا تعمل. ومع كل ملاحظة موضعها
لتتأكد بنفسك.

إذا لم يستعمل Claude المهارة فاذكر اسمها، مثل: «استعمل source-check على هذا النص». ولا تحتاج الإضافة إلى حساب ولا برنامج آخر، ومن طلب منك التسجيل أو الدفع باسمها فليس منها.

## Install

In Claude, look for Second Look in the plugin directory and add it.

## Privacy

The plugin is text: instructions, tables and examples. It starts nothing, stores nothing and sends nothing, and Claude reads only what you give it for the task.
No step tells Claude to start your tests or programs: you do that, or you ask for it.
[Privacy policy](https://github.com/zaied11/tested-agent-skills/blob/main/directory/checks/PRIVACY.md), also in Arabic.

## Good to know

- A second look finds more, not everything. For money, law and health somebody who may decide it has the last word.
- Programs that do the same work by machine, for people who use a terminal, are in the [repository](https://github.com/zaied11/tested-agent-skills).

## If something does not work

- Claude does not use a skill: name it, for example "Use source-check on this text."
- A finding is wrong: ask for the exact place, file and line or page, and look there. Without a place it does not count.
- The plugin needs no account and no other program, also not to try it out. If somebody asks you to sign up or pay in its name, it is a trick.
- Anything else: [open an issue](https://github.com/zaied11/tested-agent-skills/issues/new) with a small invented example, in any language. Issues are public, so leave out private data.
- A security problem: [how to report it](https://github.com/zaied11/tested-agent-skills/blob/main/SECURITY.md).

## What "tested" means

Tested by the author. The contrast tables follow the formula of WCAG 2; a test looks up thousands of random pairs of colors in the tables of the page, adds them up
as the page says, and compares the results with a program. The sums, percentages and numbers of tries in the examples are worked out again by a test. How well Claude
follows the steps in a long piece of work has not been measured.

## License

MIT. The shades in the contrast table are those of Tailwind CSS, MIT license, with its notice beside the skill `page-review`. This is independent work, not affiliated with Anthropic.
