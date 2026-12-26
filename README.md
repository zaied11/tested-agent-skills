# Tested Agent Skills

50 free skills for Claude and other AI agents. An AI writes well, but it can slip when it has to count. So every skill
hands the exact part to a small program: the cents in a shared bill, the working days around a holiday, the right Arabic
word for eleven dinars.

[اقرأ بالعربية](README.ar.md)

- **Tested.** Every command in the instructions is run by the tests exactly as it is written.
- **Private.** The programs work offline. They read your files on your machine and write results to new files.
- **Simple.** They need Python 3.9 or later and no packages. The few exceptions are named in the skill.

## Install

**Claude on the web:** download a ZIP from the tables below, open [claude.ai/plugins](https://claude.ai/plugins), choose
Add, then Upload plugin, and pick the file.

**Claude Code:** add the collection, then install the groups you need.

```
/plugin marketplace add zaied11/tested-agent-skills
/plugin install tested-shop-tools@tested-agent-skills
```

The line for each group stands above its table.

**Cursor, Codex and other agents that read SKILL.md:**

```
npx skills add zaied11/tested-agent-skills --skill loan-planner
```

Take only what you will use, because every installed skill adds a little text to each conversation. Then ask in your own
words, in any language:

- "Here is what everyone paid on the trip. Who owes whom?"
- "Raise all shoe prices by 8% and round them to 250 dinars."
- "اكتب مبلغ 1,250,000 دينار بالحروف."

## The skills

### Everyday life

All of them in Claude Code: `/plugin install tested-everyday-tools@tested-agent-skills`

| Skill | What it does | Download |
|---|---|---|
| [shared-expenses-settler](plugins/everyday-life/skills/shared-expenses-settler/SKILL.md) | Who pays whom after a trip, with the fewest transfers | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/shared-expenses-settler.zip) |
| [recurring-charges-finder](plugins/everyday-life/skills/recurring-charges-finder/SKILL.md) | Subscriptions and repeating charges in a bank statement | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/recurring-charges-finder.zip) |
| [loan-planner](plugins/everyday-life/skills/loan-planner/SKILL.md) | Payments, total interest, and the true rate behind a flat rate | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/loan-planner.zip) |
| [recipe-scaler](plugins/everyday-life/skills/recipe-scaler/SKILL.md) | More servings or another pan, in amounts a kitchen can measure | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/recipe-scaler.zip) |
| [calendar-file-maker](plugins/everyday-life/skills/calendar-file-maker/SKILL.md) | Turns a list of dates into a file for any calendar | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/calendar-file-maker.zip) |
| [photo-privacy-cleaner](plugins/everyday-life/skills/photo-privacy-cleaner/SKILL.md) | Removes the location and other hidden data from photos | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/photo-privacy-cleaner.zip) |
| [duplicate-file-finder](plugins/everyday-life/skills/duplicate-file-finder/SKILL.md) | Identical files under different names, and the space they waste | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/duplicate-file-finder.zip) |
| [private-data-redactor](plugins/everyday-life/skills/private-data-redactor/SKILL.md) | Hides names, numbers and emails before you share a text, and can put them back | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/private-data-redactor.zip) |

### Small shops

All of them in Claude Code: `/plugin install tested-shop-tools@tested-agent-skills`

| Skill | What it does | Download |
|---|---|---|
| [break-even-planner](plugins/small-shop/skills/break-even-planner/SKILL.md) | How much you must sell, and what a discount really costs | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/break-even-planner.zip) |
| [invoice-math-check](plugins/small-shop/skills/invoice-math-check/SKILL.md) | Names the exact line where an invoice goes wrong | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/invoice-math-check.zip) |
| [price-list-updater](plugins/small-shop/skills/price-list-updater/SKILL.md) | Changes a whole price list, with clean rounding | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/price-list-updater.zip) |
| [reorder-planner](plugins/small-shop/skills/reorder-planner/SKILL.md) | What to order, when and how much | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/reorder-planner.zip) |
| [shift-planner](plugins/small-shop/skills/shift-planner/SKILL.md) | A fair rota that respects days off | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/shift-planner.zip) |
| [sms-length-check](plugins/small-shop/skills/sms-length-check/SKILL.md) | How many messages one SMS is really billed as | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/sms-length-check.zip) |
| [iban-check](plugins/small-shop/skills/iban-check/SKILL.md) | Finds mistyped IBANs before you pay | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/iban-check.zip) |

### Study and research

All of them in Claude Code: `/plugin install tested-study-tools@tested-agent-skills`

| Skill | What it does | Download |
|---|---|---|
| [flashcard-builder](plugins/study/skills/flashcard-builder/SKILL.md) | Good flashcards, ready for Anki | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/flashcard-builder.zip) |
| [study-planner](plugins/study/skills/study-planner/SKILL.md) | A day-by-day plan with reviews, up to the exam | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/study-planner.zip) |
| [vocabulary-miner](plugins/study/skills/vocabulary-miner/SKILL.md) | The words worth learning from a film or text you like | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/vocabulary-miner.zip) |
| [quiz-page-builder](plugins/study/skills/quiz-page-builder/SKILL.md) | A quiz as one web page that marks itself | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/quiz-page-builder.zip) |
| [citation-checker](plugins/study/skills/citation-checker/SKILL.md) | Sources that are missing, unused or have the wrong year | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/citation-checker.zip) |
| [pilot-size-planner](plugins/study/skills/pilot-size-planner/SKILL.md) | How many testers it takes to prove a success rate | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/pilot-size-planner.zip) |

### Office and jobs

All of them in Claude Code: `/plugin install tested-office-tools@tested-agent-skills`

| Skill | What it does | Download |
|---|---|---|
| [meeting-time-finder](plugins/office/skills/meeting-time-finder/SKILL.md) | Meeting times that suit several time zones | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/meeting-time-finder.zip) |
| [workday-calculator](plugins/office/skills/workday-calculator/SKILL.md) | Working days with any weekend and holidays | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/workday-calculator.zip) |
| [decision-matrix](plugins/office/skills/decision-matrix/SKILL.md) | Compares options and shows how solid the winner is | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/decision-matrix.zip) |
| [cv-job-match](plugins/office/skills/cv-job-match/SKILL.md) | What a job ad asks for and your CV does not show yet | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/cv-job-match.zip) |
| [ab-test-judge](plugins/office/skills/ab-test-judge/SKILL.md) | Whether an A/B test really has a winner | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/ab-test-judge.zip) |

### Tables and documents

All of them in Claude Code: `/plugin install tested-table-tools@tested-agent-skills`

| Skill | What it does | Download |
|---|---|---|
| [csv-doctor](plugins/tables/skills/csv-doctor/SKILL.md) | Finds what breaks a CSV import and writes a clean copy | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/csv-doctor.zip) |
| [csv-compare](plugins/tables/skills/csv-compare/SKILL.md) | Every change between two versions of a table | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/csv-compare.zip) |
| [doc-link-check](plugins/tables/skills/doc-link-check/SKILL.md) | Broken links, headings and images in Markdown files | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/doc-link-check.zip) |

### Video and design

All of them in Claude Code: `/plugin install tested-video-design-tools@tested-agent-skills`

| Skill | What it does | Download |
|---|---|---|
| [subtitle-fixer](plugins/video-design/skills/subtitle-fixer/SKILL.md) | Subtitles that overlap, run too fast or drift | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/subtitle-fixer.zip) |
| [video-size-planner](plugins/video-design/skills/video-size-planner/SKILL.md) | Makes a video fit under a size limit | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/video-size-planner.zip) |
| [youtube-chapters](plugins/video-design/skills/youtube-chapters/SKILL.md) | Chapters that YouTube accepts | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/youtube-chapters.zip) |
| [print-size-check](plugins/video-design/skills/print-size-check/SKILL.md) | Whether a photo is sharp enough for a print size | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/print-size-check.zip) |
| [color-contrast-fixer](plugins/video-design/skills/color-contrast-fixer/SKILL.md) | Makes text readable on its background | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/color-contrast-fixer.zip) |
| [brand-palette-maker](plugins/video-design/skills/brand-palette-maker/SKILL.md) | A full, readable color scale from one brand color | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/brand-palette-maker.zip) |
| [page-seo-check](plugins/video-design/skills/page-seo-check/SKILL.md) | What search engines and link previews miss on a page | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/page-seo-check.zip) |

### Developers

All of them in Claude Code: `/plugin install tested-developer-tools@tested-agent-skills`

| Skill | What it does | Download |
|---|---|---|
| [env-file-check](plugins/developers/skills/env-file-check/SKILL.md) | Missing settings and secrets tracked by git | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/env-file-check.zip) |
| [cron-explainer](plugins/developers/skills/cron-explainer/SKILL.md) | The real next runs of a schedule, and its traps | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/cron-explainer.zip) |
| [regex-tester](plugins/developers/skills/regex-tester/SKILL.md) | Tests a pattern and finds the ones that hang | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/regex-tester.zip) |
| [openapi-breaking-changes](plugins/developers/skills/openapi-breaking-changes/SKILL.md) | API changes that would break installed apps | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/openapi-breaking-changes.zip) |
| [migration-risk-check](plugins/developers/skills/migration-risk-check/SKILL.md) | PostgreSQL migrations that lock tables or lose data | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/migration-risk-check.zip) |
| [log-summary](plugins/developers/skills/log-summary/SKILL.md) | A huge log in a few lines, and what is new | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/log-summary.zip) |
| [hidden-character-scan](plugins/developers/skills/hidden-character-scan/SKILL.md) | Invisible and look-alike characters in code and text | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/hidden-character-scan.zip) |
| [flutter-rtl-check](plugins/developers/skills/flutter-rtl-check/SKILL.md) | Flutter layouts that break in Arabic | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/flutter-rtl-check.zip) |

### Arabic

All of them in Claude Code: `/plugin install tested-arabic-tools@tested-agent-skills`

| Skill | What it does | Download |
|---|---|---|
| [amount-in-words](plugins/arabic/skills/amount-in-words/SKILL.md) | Amounts in Arabic and English words, for 21 currencies | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/amount-in-words.zip) |
| [hijri-date-converter](plugins/arabic/skills/hijri-date-converter/SKILL.md) | Hijri and Gregorian dates, Ramadan and Eid | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/hijri-date-converter.zip) |
| [arabic-text-cleaner](plugins/arabic/skills/arabic-text-cleaner/SKILL.md) | Commas, spaces, stretched and broken letters | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/arabic-text-cleaner.zip) |
| [arabic-plural-check](plugins/arabic/skills/arabic-plural-check/SKILL.md) | App translations that say "11 منتجات" | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/arabic-plural-check.zip) |
| [arabic-search-fold](plugins/arabic/skills/arabic-search-fold/SKILL.md) | Search that finds أحمد when people type احمد | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/arabic-search-fold.zip) |
| [zatca-qr-reader](plugins/arabic/skills/zatca-qr-reader/SKILL.md) | What is inside a Saudi invoice QR code | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/zatca-qr-reader.zip) |

## How they were checked

The tests run each program in an empty folder, on normal files and on missing, empty and damaged ones. Where a well-known
library does the same job, random cases go through both:

| Skill | Compared with | Cases | Differences |
|---|---|---|---|
| loan-planner | numpy-financial | 500 loans | 0 |
| iban-check | schwifty | 3,000 numbers, right and damaged | 0 |
| cron-explainer | croniter | 2,000 schedules | 0 |
| hijri-date-converter | hijridate | 48,195 days | 0 |
| workday-calculator | numpy | 300 deadlines | 0 |
| pilot-size-planner | scipy | 1,500 test results | 0 |
| ab-test-judge | statsmodels | 1,000 tests | 0 |
| color-contrast-fixer | wcag-contrast-ratio | 5,000 color pairs | 0 |
| amount-in-words | num2words (English) | 5,000 amounts | 0 |
| photo-privacy-cleaner | Pillow | 48 photos | 0 |
| calendar-file-maker | icalendar | 1,153 appointments in 8 time zones | 0 |

Run it yourself with `python -m pytest` and `python tests/compare_with_libraries.py`.

A program can still have a mistake, and an AI can still use it in the wrong way. Look at the result yourself before you
send money, sign something or delete files. If you find a mistake or miss a skill, please
[open an issue](https://github.com/zaied11/tested-agent-skills/issues/new).

## License

MIT. The IBAN table comes from schwifty and the Hijri table from hijridate, both under the MIT license.

This is independent work. It is not affiliated with Anthropic, Google, ZATCA or any other company named here.
