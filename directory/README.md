# Text editions for the Claude directory

The plugin directory inside Claude takes programs only from organizations that Anthropic has verified. From everybody else it takes text, JSON, YAML and
pictures. This folder holds editions that keep to this rule: written steps, tables and worked examples. The versions with programs are in [plugins/](../plugins), and
each of the 65 programs there has a page of text, here or in [more-pages/](../more-pages).

- [Country by Country](world): six skills. What changes from one country to the next, such as time zones, recipe measures and bank details
- [Second Look](checks): seven skills. Second looks at work that an AI has done, such as sources, plans, code changes and web pages
- [Calm Deploys](deploy): eight skills. Before software goes out: schedules, settings, migrations, API changes, logs
- [Shop Counter](shop): eight skills. A small shop anywhere: prices, invoices in 35 languages, stock, shifts
- [Home Ledger](home): eight skills. A household: spending, subscriptions, shared costs, loans, private data
- [Desk Lamp](desk): eleven skills. Work and study: hours, dates, choices, tests, references, cards, plans
- [Tidy Pages](pages): nine skills. Tables, documents, web pages and videos
- [Tested Arabic Tools](arabic): five skills. Arabic: amounts in words, Hijri dates, punctuation, plurals, search

## Which page belongs to which program

**Country by Country**

| With a program | Only text |
|---|---|
| [meeting-time-finder](../plugins/office/skills/meeting-time-finder/SKILL.md) | [time-zones](world/skills/time-zones/SKILL.md) |
| [recipe-scaler](../plugins/everyday-life/skills/recipe-scaler/SKILL.md) | [cooking-measures](world/skills/cooking-measures/SKILL.md) |
| [print-size-check](../plugins/video-design/skills/print-size-check/SKILL.md) | [paper-and-photo-sizes](world/skills/paper-and-photo-sizes/SKILL.md) |
| [iban-check](../plugins/small-shop/skills/iban-check/SKILL.md) | [bank-details](world/skills/bank-details/SKILL.md) |
| [qr-code-explainer](../plugins/everyday-life/skills/qr-code-explainer/SKILL.md) | [qr-code-content](../more-pages/qr-code-content/SKILL.md) |
| [subtitle-fixer](../plugins/video-design/skills/subtitle-fixer/SKILL.md) | [subtitle-limits](world/skills/subtitle-limits/SKILL.md) |
| | [numbers-dates-money](world/skills/numbers-dates-money/SKILL.md) |

**Second Look**

| With a program | Only text |
|---|---|
| [source-tracer](../plugins/ai-agents/skills/source-tracer/SKILL.md) | [source-check](checks/skills/source-check/SKILL.md) |
| [plan-interview](../plugins/ai-agents/skills/plan-interview/SKILL.md) | [plan-questions](checks/skills/plan-questions/SKILL.md) |
| [change-check](../plugins/developers/skills/change-check/SKILL.md) | [change-review](checks/skills/change-review/SKILL.md) |
| [test-strength-check](../plugins/developers/skills/test-strength-check/SKILL.md) | [test-gaps](checks/skills/test-gaps/SKILL.md) |
| [bug-shrinker](../plugins/developers/skills/bug-shrinker/SKILL.md) | [bug-halving](checks/skills/bug-halving/SKILL.md) |
| [page-design-check](../plugins/video-design/skills/page-design-check/SKILL.md) | [page-review](checks/skills/page-review/SKILL.md) |
| [agent-notes-check](../plugins/ai-agents/skills/agent-notes-check/SKILL.md) | [notes-review](../more-pages/notes-review/SKILL.md) |
| [skill-doctor](../plugins/ai-agents/skills/skill-doctor/SKILL.md) | [skill-review](checks/skills/skill-review/SKILL.md) |
| [skill-safety-check](../plugins/ai-agents/skills/skill-safety-check/SKILL.md) | [skill-safety](../more-pages/skill-safety/SKILL.md) |
| [command-guard](../plugins/ai-agents/skills/command-guard/SKILL.md) | [risky-commands](../more-pages/risky-commands/SKILL.md) |

**Calm Deploys**

| With a program | Only text |
|---|---|
| [cron-explainer](../plugins/developers/skills/cron-explainer/SKILL.md) | [cron-lines](deploy/skills/cron-lines/SKILL.md) |
| [env-file-check](../plugins/developers/skills/env-file-check/SKILL.md) | [env-files](deploy/skills/env-files/SKILL.md) |
| [migration-risk-check](../plugins/developers/skills/migration-risk-check/SKILL.md) | [migration-locks](deploy/skills/migration-locks/SKILL.md) |
| [openapi-breaking-changes](../plugins/developers/skills/openapi-breaking-changes/SKILL.md) | [api-changes](deploy/skills/api-changes/SKILL.md) |
| [log-summary](../plugins/developers/skills/log-summary/SKILL.md) | [log-reading](deploy/skills/log-reading/SKILL.md) |
| [regex-tester](../plugins/developers/skills/regex-tester/SKILL.md) | [regex-review](deploy/skills/regex-review/SKILL.md) |
| [hidden-character-scan](../plugins/developers/skills/hidden-character-scan/SKILL.md) | [invisible-characters](deploy/skills/invisible-characters/SKILL.md) |
| [flutter-rtl-check](../plugins/developers/skills/flutter-rtl-check/SKILL.md) | [flutter-right-to-left](deploy/skills/flutter-right-to-left/SKILL.md) |

**Shop Counter**

| With a program | Only text |
|---|---|
| [break-even-planner](../plugins/small-shop/skills/break-even-planner/SKILL.md) | [break-even](shop/skills/break-even/SKILL.md) |
| [invoice-maker](../plugins/small-shop/skills/invoice-maker/SKILL.md) | [invoice-writing](shop/skills/invoice-writing/SKILL.md) |
| [invoice-math-check](../plugins/small-shop/skills/invoice-math-check/SKILL.md) | [invoice-sums](shop/skills/invoice-sums/SKILL.md) |
| [price-list-updater](../plugins/small-shop/skills/price-list-updater/SKILL.md) | [price-changes](shop/skills/price-changes/SKILL.md) |
| [reorder-planner](../plugins/small-shop/skills/reorder-planner/SKILL.md) | [when-to-reorder](shop/skills/when-to-reorder/SKILL.md) |
| [shift-planner](../plugins/small-shop/skills/shift-planner/SKILL.md) | [shift-rota](shop/skills/shift-rota/SKILL.md) |
| [sms-length-check](../plugins/small-shop/skills/sms-length-check/SKILL.md) | [text-message-length](shop/skills/text-message-length/SKILL.md) |
| [mail-merge](../plugins/office/skills/mail-merge/SKILL.md) | [letters-from-a-list](shop/skills/letters-from-a-list/SKILL.md) |

**Home Ledger**

| With a program | Only text |
|---|---|
| [spending-summary](../plugins/everyday-life/skills/spending-summary/SKILL.md) | [where-money-goes](home/skills/where-money-goes/SKILL.md) |
| [recurring-charges-finder](../plugins/everyday-life/skills/recurring-charges-finder/SKILL.md) | [hidden-subscriptions](home/skills/hidden-subscriptions/SKILL.md) |
| [shared-expenses-settler](../plugins/everyday-life/skills/shared-expenses-settler/SKILL.md) | [who-owes-whom](home/skills/who-owes-whom/SKILL.md) |
| [loan-planner](../plugins/everyday-life/skills/loan-planner/SKILL.md) | [loan-costs](home/skills/loan-costs/SKILL.md) |
| [calendar-file-maker](../plugins/everyday-life/skills/calendar-file-maker/SKILL.md) | [calendar-files](home/skills/calendar-files/SKILL.md) |
| [photo-privacy-cleaner](../plugins/everyday-life/skills/photo-privacy-cleaner/SKILL.md) | [photo-traces](home/skills/photo-traces/SKILL.md) |
| [private-data-redactor](../plugins/everyday-life/skills/private-data-redactor/SKILL.md) | [redact-private-data](home/skills/redact-private-data/SKILL.md) |
| [duplicate-file-finder](../plugins/everyday-life/skills/duplicate-file-finder/SKILL.md) | [double-files](home/skills/double-files/SKILL.md) |

**Desk Lamp**

| With a program | Only text |
|---|---|
| [timesheet-calculator](../plugins/office/skills/timesheet-calculator/SKILL.md) | [work-hours](desk/skills/work-hours/SKILL.md) |
| [workday-calculator](../plugins/office/skills/workday-calculator/SKILL.md) | [working-days](desk/skills/working-days/SKILL.md) |
| [decision-matrix](../plugins/office/skills/decision-matrix/SKILL.md) | [weigh-options](desk/skills/weigh-options/SKILL.md) |
| [ab-test-judge](../plugins/office/skills/ab-test-judge/SKILL.md) | [split-test](desk/skills/split-test/SKILL.md) |
| [cv-job-match](../plugins/office/skills/cv-job-match/SKILL.md) | [cv-and-job-ad](desk/skills/cv-and-job-ad/SKILL.md) |
| [citation-checker](../plugins/study/skills/citation-checker/SKILL.md) | [reference-check](desk/skills/reference-check/SKILL.md) |
| [flashcard-builder](../plugins/study/skills/flashcard-builder/SKILL.md) | [flash-cards](desk/skills/flash-cards/SKILL.md) |
| [quiz-page-builder](../plugins/study/skills/quiz-page-builder/SKILL.md) | [quiz-writing](desk/skills/quiz-writing/SKILL.md) |
| [study-planner](../plugins/study/skills/study-planner/SKILL.md) | [study-calendar](desk/skills/study-calendar/SKILL.md) |
| [vocabulary-miner](../plugins/study/skills/vocabulary-miner/SKILL.md) | [words-from-a-text](desk/skills/words-from-a-text/SKILL.md) |
| [pilot-size-planner](../plugins/study/skills/pilot-size-planner/SKILL.md) | [sample-size](desk/skills/sample-size/SKILL.md) |

**Tidy Pages**

| With a program | Only text |
|---|---|
| [csv-compare](../plugins/tables/skills/csv-compare/SKILL.md) | [compare-two-lists](pages/skills/compare-two-lists/SKILL.md) |
| [csv-doctor](../plugins/tables/skills/csv-doctor/SKILL.md) | [broken-tables](pages/skills/broken-tables/SKILL.md) |
| [list-matcher](../plugins/tables/skills/list-matcher/SKILL.md) | [same-name-other-spelling](pages/skills/same-name-other-spelling/SKILL.md) |
| [doc-link-check](../plugins/tables/skills/doc-link-check/SKILL.md) | [links-in-documents](pages/skills/links-in-documents/SKILL.md) |
| [color-contrast-fixer](../plugins/video-design/skills/color-contrast-fixer/SKILL.md) | [readable-colors](pages/skills/readable-colors/SKILL.md) |
| [brand-palette-maker](../plugins/video-design/skills/brand-palette-maker/SKILL.md) | [brand-colors](pages/skills/brand-colors/SKILL.md) |
| [page-seo-check](../plugins/video-design/skills/page-seo-check/SKILL.md) | [page-in-search](pages/skills/page-in-search/SKILL.md) |
| [video-size-planner](../plugins/video-design/skills/video-size-planner/SKILL.md) | [video-file-size](pages/skills/video-file-size/SKILL.md) |
| [youtube-chapters](../plugins/video-design/skills/youtube-chapters/SKILL.md) | [video-chapters](pages/skills/video-chapters/SKILL.md) |

**Tested Arabic Tools**

| With a program | Only text |
|---|---|
| [amount-in-words](../plugins/arabic/skills/amount-in-words/SKILL.md) | [amount-in-words](arabic/skills/amount-in-words/SKILL.md) |
| [hijri-date-converter](../plugins/arabic/skills/hijri-date-converter/SKILL.md) | [hijri-date-converter](arabic/skills/hijri-date-converter/SKILL.md) |
| [arabic-text-cleaner](../plugins/arabic/skills/arabic-text-cleaner/SKILL.md) | [arabic-text-cleaner](arabic/skills/arabic-text-cleaner/SKILL.md) |
| [arabic-plural-check](../plugins/arabic/skills/arabic-plural-check/SKILL.md) | [arabic-plural-check](arabic/skills/arabic-plural-check/SKILL.md) |
| [arabic-search-fold](../plugins/arabic/skills/arabic-search-fold/SKILL.md) | [arabic-search-fold](arabic/skills/arabic-search-fold/SKILL.md) |

## Tables and tests

`make_world_tables.py`, `make_check_tables.py`, `make_text_tables.py` and `make_tables.py` rebuild the tables from the programs. `tests/test_world_edition.py`,
`tests/test_checks_edition.py`, `tests/test_text_editions.py` and `tests/test_directory.py` check that they are up to date, that whoever follows only the written rules
gets the same results as the programs and databases, and that nothing but text and pictures is in here.

## What a developer confirms, and how this folder keeps to it

Whoever submits a plugin confirms four statements. The person who submits reads the terms and answers for them; this is what the pages here do for it.

| The statement | In this folder |
|---|---|
| The terms and the policy of the directory are read and accepted | one job for each skill and a description that says no more; no advertising, no payments, no made pictures or voices; the notices of others beside what was made from their work; questions to try, help, support and a [way to report security problems](../SECURITY.md) |
| The privacy policy describes the data exactly | `PRIVACY.md` in each plugin, in English and Arabic, says what is read, stored, changed and sent. No step looks up or changes anything that the user did not give or ask for |
| No credentials are taken, and no code is started | no programs, hooks or servers, and no step that tells Claude to start one: where a test has to be started, the user does it. A key that turns up in a file is named by its place and never repeated |
| Anthropic may write to the contact address | only the person who submits can promise this |

`tests/test_directory.py` looks for the first three in every page, as far as a program can. The policy:
[Anthropic Software Directory Policy](https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy).
