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
/plugin install small-shop@tested-agent-skills
```

The groups are `everyday-life`, `small-shop`, `study`, `office`, `tables`, `video-design`, `developers` and `arabic`.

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

| Skill | What it does | Download |
|---|---|---|
| [shared-expenses-settler](skills/shared-expenses-settler/SKILL.md) | Who pays whom after a trip, with the fewest transfers | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/shared-expenses-settler.zip) |
| [recurring-charges-finder](skills/recurring-charges-finder/SKILL.md) | Subscriptions and repeating charges in a bank statement | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/recurring-charges-finder.zip) |
| [loan-planner](skills/loan-planner/SKILL.md) | Payments, total interest, and the true rate behind a flat rate | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/loan-planner.zip) |
| [recipe-scaler](skills/recipe-scaler/SKILL.md) | More servings or another pan, in amounts a kitchen can measure | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/recipe-scaler.zip) |
| [calendar-file-maker](skills/calendar-file-maker/SKILL.md) | Turns a list of dates into a file for any calendar | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/calendar-file-maker.zip) |
| [photo-privacy-cleaner](skills/photo-privacy-cleaner/SKILL.md) | Removes the location and other hidden data from photos | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/photo-privacy-cleaner.zip) |
| [duplicate-file-finder](skills/duplicate-file-finder/SKILL.md) | Identical files under different names, and the space they waste | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/duplicate-file-finder.zip) |
| [private-data-redactor](skills/private-data-redactor/SKILL.md) | Hides names, numbers and emails before you share a text, and can put them back | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/private-data-redactor.zip) |

### Small shops

| Skill | What it does | Download |
|---|---|---|
| [break-even-planner](skills/break-even-planner/SKILL.md) | How much you must sell, and what a discount really costs | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/break-even-planner.zip) |
| [invoice-math-check](skills/invoice-math-check/SKILL.md) | Names the exact line where an invoice goes wrong | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/invoice-math-check.zip) |
| [price-list-updater](skills/price-list-updater/SKILL.md) | Changes a whole price list, with clean rounding | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/price-list-updater.zip) |
| [reorder-planner](skills/reorder-planner/SKILL.md) | What to order, when and how much | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/reorder-planner.zip) |
| [shift-planner](skills/shift-planner/SKILL.md) | A fair rota that respects days off | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/shift-planner.zip) |
| [sms-length-check](skills/sms-length-check/SKILL.md) | How many messages one SMS is really billed as | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/sms-length-check.zip) |
| [iban-check](skills/iban-check/SKILL.md) | Finds mistyped IBANs before you pay | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/iban-check.zip) |

### Study and research

| Skill | What it does | Download |
|---|---|---|
| [flashcard-builder](skills/flashcard-builder/SKILL.md) | Good flashcards, ready for Anki | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/flashcard-builder.zip) |
| [study-planner](skills/study-planner/SKILL.md) | A day-by-day plan with reviews, up to the exam | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/study-planner.zip) |
| [vocabulary-miner](skills/vocabulary-miner/SKILL.md) | The words worth learning from a film or text you like | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/vocabulary-miner.zip) |
| [quiz-page-builder](skills/quiz-page-builder/SKILL.md) | A quiz as one web page that marks itself | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/quiz-page-builder.zip) |
| [citation-checker](skills/citation-checker/SKILL.md) | Sources that are missing, unused or have the wrong year | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/citation-checker.zip) |
| [pilot-size-planner](skills/pilot-size-planner/SKILL.md) | How many testers it takes to prove a success rate | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/pilot-size-planner.zip) |

### Office and jobs

| Skill | What it does | Download |
|---|---|---|
| [meeting-time-finder](skills/meeting-time-finder/SKILL.md) | Meeting times that suit several time zones | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/meeting-time-finder.zip) |
| [workday-calculator](skills/workday-calculator/SKILL.md) | Working days with any weekend and holidays | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/workday-calculator.zip) |
| [decision-matrix](skills/decision-matrix/SKILL.md) | Compares options and shows how solid the winner is | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/decision-matrix.zip) |
| [cv-job-match](skills/cv-job-match/SKILL.md) | What a job ad asks for and your CV does not show yet | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/cv-job-match.zip) |
| [ab-test-judge](skills/ab-test-judge/SKILL.md) | Whether an A/B test really has a winner | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/ab-test-judge.zip) |

### Tables and documents

| Skill | What it does | Download |
|---|---|---|
| [csv-doctor](skills/csv-doctor/SKILL.md) | Finds what breaks a CSV import and writes a clean copy | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/csv-doctor.zip) |
| [csv-compare](skills/csv-compare/SKILL.md) | Every change between two versions of a table | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/csv-compare.zip) |
| [doc-link-check](skills/doc-link-check/SKILL.md) | Broken links, headings and images in Markdown files | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/doc-link-check.zip) |

### Video and design

| Skill | What it does | Download |
|---|---|---|
| [subtitle-fixer](skills/subtitle-fixer/SKILL.md) | Subtitles that overlap, run too fast or drift | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/subtitle-fixer.zip) |
| [video-size-planner](skills/video-size-planner/SKILL.md) | Makes a video fit under a size limit | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/video-size-planner.zip) |
| [youtube-chapters](skills/youtube-chapters/SKILL.md) | Chapters that YouTube accepts | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/youtube-chapters.zip) |
| [print-size-check](skills/print-size-check/SKILL.md) | Whether a photo is sharp enough for a print size | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/print-size-check.zip) |
| [color-contrast-fixer](skills/color-contrast-fixer/SKILL.md) | Makes text readable on its background | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/color-contrast-fixer.zip) |
| [brand-palette-maker](skills/brand-palette-maker/SKILL.md) | A full, readable color scale from one brand color | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/brand-palette-maker.zip) |
| [page-seo-check](skills/page-seo-check/SKILL.md) | What search engines and link previews miss on a page | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/page-seo-check.zip) |

### Developers

| Skill | What it does | Download |
|---|---|---|
| [env-file-check](skills/env-file-check/SKILL.md) | Missing settings and secrets tracked by git | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/env-file-check.zip) |
| [cron-explainer](skills/cron-explainer/SKILL.md) | The real next runs of a schedule, and its traps | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/cron-explainer.zip) |
| [regex-tester](skills/regex-tester/SKILL.md) | Tests a pattern and finds the ones that hang | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/regex-tester.zip) |
| [openapi-breaking-changes](skills/openapi-breaking-changes/SKILL.md) | API changes that would break installed apps | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/openapi-breaking-changes.zip) |
| [migration-risk-check](skills/migration-risk-check/SKILL.md) | PostgreSQL migrations that lock tables or lose data | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/migration-risk-check.zip) |
| [log-summary](skills/log-summary/SKILL.md) | A huge log in a few lines, and what is new | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/log-summary.zip) |
| [hidden-character-scan](skills/hidden-character-scan/SKILL.md) | Invisible and look-alike characters in code and text | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/hidden-character-scan.zip) |
| [flutter-rtl-check](skills/flutter-rtl-check/SKILL.md) | Flutter layouts that break in Arabic | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/flutter-rtl-check.zip) |

### Arabic

| Skill | What it does | Download |
|---|---|---|
| [amount-in-words](skills/amount-in-words/SKILL.md) | Amounts in Arabic and English words, for 21 currencies | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/amount-in-words.zip) |
| [hijri-date-converter](skills/hijri-date-converter/SKILL.md) | Hijri and Gregorian dates, Ramadan and Eid | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/hijri-date-converter.zip) |
| [arabic-text-cleaner](skills/arabic-text-cleaner/SKILL.md) | Commas, spaces, stretched and broken letters | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/arabic-text-cleaner.zip) |
| [arabic-plural-check](skills/arabic-plural-check/SKILL.md) | App translations that say "11 منتجات" | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/arabic-plural-check.zip) |
| [arabic-search-fold](skills/arabic-search-fold/SKILL.md) | Search that finds أحمد when people type احمد | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/arabic-search-fold.zip) |
| [zatca-qr-reader](skills/zatca-qr-reader/SKILL.md) | What is inside a Saudi invoice QR code | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/zatca-qr-reader.zip) |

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
