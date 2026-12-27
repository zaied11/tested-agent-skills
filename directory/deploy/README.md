# Calm Deploys

For everyone who puts software into the hands of others. What goes wrong on the day of a release is seldom the code that everybody looked at. It is the
backup that starts in another time zone, the key that is missing on the server, the migration that stops the shop, or the field that an old app still
needs. These eight skills give Claude exact tables, written steps and worked examples for these places.

## Skills

- **cron-lines**: What a cron line really does, its next dates, and the traps with days and time zones
- **env-files**: Settings that the code needs and `.env` lacks, and the other way round, without ever asking for a value
- **migration-locks**: Which statement of a PostgreSQL migration stops the app or loses data, and the safer way
- **api-changes**: What breaks apps that are already installed when an API changes, field by field
- **log-reading**: A long log as a short story: what came first, and what only followed
- **regex-review**: What a pattern accepts by mistake, and whether it can freeze a server
- **invisible-characters**: Why two texts look the same and still differ
- **flutter-right-to-left**: What looks wrong in a Flutter app in Arabic, Hebrew, Persian or Urdu

## Try asking

- "What does `30 6 1-7 * 1` do? Give me the next dates."
- "Is this migration safe on a table with five million rows?"
- "We want to rename a field in our API. Who breaks?"
- "The names of my settings are below. What is missing on the server?"
- "What went wrong first in this log?"
- "Can `^(a+)+$` freeze my server?"

It works in the language you write in:

- «¿Esta migración bloquea la tabla de pedidos?»
- «Que fait cette ligne cron, et dans quel fuseau horaire ?»
- «Welche Änderung an dieser API bricht alte Apps?»
- «这个正则表达式会不会卡死服务器？»
- «هل يوقف هذا التعديل على قاعدة البيانات التطبيق؟»

## بالعربية

ثماني مهارات لمن يسلّم برنامجه إلى الناس: ما الذي يفعله سطر cron حقًا ومتى يعمل، وما الناقص من الإعدادات على الخادم دون السؤال عن قيمها، وأي أمر في تعديل
قاعدة PostgreSQL يوقف التطبيق أو يضيّع بيانات، وما الذي ينكسر في التطبيقات المثبتة عندما تتغير الواجهة البرمجية، وما حدث أولًا في سجل طويل، وهل يجمّد نمط
البحث الخادم، ولماذا يختلف نصان يبدوان متشابهين، وما ينقلب في شاشات Flutter بالعربية.

إذا لم يستعمل Claude المهارة فاذكر اسمها، مثل: «استعمل migration-locks على هذا الملف». ولا تحتاج الإضافة إلى حساب ولا مفتاح ولا برنامج آخر، ومن طلب منك ذلك باسمها فليس منها.

## Install

- In Claude on the web: [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/calm-deploys.zip), then
  [claude.ai/plugins](https://claude.ai/plugins), Add, Upload plugin.
- In Claude Code:

```
/plugin install calm-deploys --marketplace zaied11/tested-agent-skills
```

## Privacy

The plugin is text: instructions, tables and examples. It starts nothing, stores nothing and sends nothing, and Claude reads only what you give it for the
task. No step tells Claude to start your programs or to touch a server: you do that.
[Privacy policy](https://github.com/zaied11/tested-agent-skills/blob/main/directory/deploy/PRIVACY.md), also in Arabic.

## Good to know

- The table of migrations is for PostgreSQL. Other databases lock differently.
- A text cannot see your server. Try a migration on a copy with as many rows as the real one.
- Never paste the value of a key or a password. The name is enough. A value that was shown to somebody has to be changed.
- Programs that do the same work by machine, for people who use a terminal, are in the [repository](https://github.com/zaied11/tested-agent-skills).

## If something does not work

- Claude does not use a skill: name it, for example "Use cron-lines for this."
- A result looks wrong: ask for the line of the table it was taken from, and for the steps one by one.
- The plugin needs no account, no key and no other program, also not to try it out. If somebody asks you for one in its name, it is a trick.
- Anything else: [open an issue](https://github.com/zaied11/tested-agent-skills/issues/new) with a small invented example, in any language. Issues are public, so leave out private data.
- A security problem: [how to report it](https://github.com/zaied11/tested-agent-skills/blob/main/SECURITY.md).

## What "tested" means

Tested by the author. A test follows only what is written on the pages and compares the results with the programs in the repository: the dates of the cron
lines, every statement in the table of migrations, every line in the table of API changes, each Flutter example before and after, every hidden sign, and
every pattern with thousands of random texts and with a clock.

## License

MIT. The names of the hidden signs come from the Unicode Character Database. This is independent work, not affiliated with Anthropic.
