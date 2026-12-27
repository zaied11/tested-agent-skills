# Tidy Pages

For tables, documents, web pages and videos that somebody else has to open. There a small fault is enough: letters like Ã© in a customer list, a link that
breaks because of one capital, gray text that nobody can read outdoors, a video two megabytes too large. These nine skills give Claude exact tables,
written steps and worked examples to find and repair it.

## Skills

- **compare-two-lists**: What is new, gone and changed between two versions of a table, with formulas
- **broken-tables**: Damaged letters, shifted rows, lost zeros and swapped dates after an import
- **same-name-other-spelling**: Two lists brought together although the names are written differently
- **links-in-documents**: Links, anchors and pictures in Markdown, in every language
- **readable-colors**: Is this text readable on this color, and which color would be
- **brand-colors**: A full set of readable colors from one brand color, light and dark
- **page-in-search**: What a web page needs for search engines and link previews
- **video-file-size**: Which bitrate and picture size make a video fit a limit
- **video-chapters**: Chapters for YouTube from a transcript, checked by its rules

## Try asking

- "What changed between these two price lists?"
- "My customer list shows MÃ¼ller. What happened?"
- "Can people read #8a8a8a on white?"
- "Our color is #0f766e. Make the colors for the website, also for dark mode."
- "A video of 12 minutes has to be under 25 MB. How?"
- "Make chapters from this transcript."

It works in the language you write in:

- «¿Quién de esta lista todavía no ha pagado?»
- «Pourquoi mon fichier CSV affiche-t-il des caractères bizarres ?»
- «Welche Links in dieser README gehen auf GitHub nicht?»
- «このページのタイトルと説明文を直して。»
- «لماذا تظهر الحروف العربية رموزًا غريبة في إكسل؟»

## بالعربية

تسع مهارات للجداول والمستندات وصفحات الويب والفيديو: ما الجديد وما المحذوف وما المتغير بين نسختين من جدول مع معادلات جاهزة، ولماذا تظهر الحروف رموزًا غريبة
أو تضيع الأصفار عند الاستيراد وكيف يُفتح الملف صحيحًا، وجمع قائمتين كُتبت فيهما الأسماء بأشكال مختلفة، والروابط المكسورة في ملفات Markdown، وهل يُقرأ هذا
اللون على هذه الخلفية، وألوان كاملة من لون علامتك، وما تحتاج إليه صفحتك في محركات البحث، وكيف يصغر الفيديو تحت حد معيّن، وفصول يوتيوب من نص الفيديو.

إذا لم يستعمل Claude المهارة فاذكر اسمها، مثل: «استعمل broken-tables مع هذا الجدول». ولا تحتاج الإضافة إلى حساب ولا مفتاح ولا برنامج آخر، ومن طلب منك ذلك باسمها فليس منها.

## Install

- In Claude on the web: [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/tidy-pages.zip), then
  [claude.ai/plugins](https://claude.ai/plugins), Add, Upload plugin.
- In Claude Code:

```
/plugin install tidy-pages --marketplace zaied11/tested-agent-skills
```

## Privacy

The plugin is text: instructions, tables and examples. It starts nothing, stores nothing and sends nothing, and Claude reads only what you give it for the
task. It opens no link and no file by itself: you give Claude the text, or you ask for it.
[Privacy policy](https://github.com/zaied11/tested-agent-skills/blob/main/directory/pages/PRIVACY.md), also in Arabic.

## Good to know

- For more than about 100 rows use the formulas: reading long tables goes wrong, for people and for Claude.
- A pair of names marked as likely is a guess. Do not send a reminder because of one.
- Limits of mail and messenger apps change. Look up the present one before you shrink a video.
- Programs that do the same work by machine, for people who use a terminal, are in the [repository](https://github.com/zaied11/tested-agent-skills).

## If something does not work

- Claude does not use a skill: name it, for example "Use compare-two-lists for this."
- A result looks wrong: ask for the line of the table it was taken from, and for the steps one by one.
- The plugin needs no account, no key and no other program, also not to try it out. If somebody asks you for one in its name, it is a trick.
- Anything else: [open an issue](https://github.com/zaied11/tested-agent-skills/issues/new) with a small invented example, in any language. Issues are public, so leave out private data.
- A security problem: [how to report it](https://github.com/zaied11/tested-agent-skills/blob/main/SECURITY.md).

## What "tested" means

Tested by the author. The contrast tables follow the formula of WCAG 2, and a test compares thousands of random pairs with it. Every damaged letter in the
list is turned back into the right one by a test. The anchors, search checks, video sizes and chapters go through the programs in the repository, and the
formulas were tried in LibreOffice. The lists of spellings and company forms were written by hand and are not complete.

## License

MIT. This is independent work, not affiliated with Anthropic.
