<p align="center"><img src="assets/cover.png" alt="Tested Agent Skills" width="100%"></p>

<h1 align="center">Tested Agent Skills · مهارات مُختبَرة</h1>

<p align="center">
<a href="https://github.com/zaied11/tested-agent-skills/actions/workflows/tests.yml"><img src="https://github.com/zaied11/tested-agent-skills/actions/workflows/tests.yml/badge.svg" alt="tests"></a>
<img src="https://img.shields.io/badge/plugins-8-0f766e" alt="8 plugins">
<img src="https://img.shields.io/badge/skills_with_programs-65-1d4ed8" alt="65 skills with programs">
<a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-64748b" alt="MIT license"></a>
</p>

<p align="center"><a href="#plugins"><b>Plugins</b></a> · <a href="CATALOG.md"><b>Catalog</b></a> · <a href="README.ar.md"><b>العربية</b></a></p>

## Plugins

In Claude, search the plugin directory for a name and add it. Seven are there now; Tidy Pages is waiting for review.

| Plugin | Skills |
|---|:---:|
| <img src="assets/world.png" width="28" align="top" alt=""> **[Country by Country](directory/world/README.md)**<br>Time zones, numbers and dates, recipe measures, paper sizes, bank details | 6 |
| <img src="assets/checks.png" width="28" align="top" alt=""> **[Second Look](directory/checks/README.md)**<br>A second check of work an AI has done: sources, plans, code, web pages | 6 |
| <img src="assets/deploy.png" width="28" align="top" alt=""> **[Calm Deploys](directory/deploy/README.md)**<br>Before shipping software: schedules, settings, databases, logs | 8 |
| <img src="assets/shop.png" width="28" align="top" alt=""> **[Shop Counter](directory/shop/README.md)**<br>A small shop: invoices, prices, stock, shifts, break-even | 8 |
| <img src="assets/home.png" width="28" align="top" alt=""> **[Home Ledger](directory/home/README.md)**<br>Money and files at home: spending, loans, shared costs, private data | 8 |
| <img src="assets/desk.png" width="28" align="top" alt=""> **[Desk Lamp](directory/desk/README.md)**<br>Work and study: hours, decisions, CV, flash cards, study plans | 11 |
| <img src="assets/pages.png" width="28" align="top" alt=""> **[Tidy Pages](directory/pages/README.md)**<br>Tables, documents, web pages and videos that others open | 9 |
| <img src="assets/arabic.png" width="28" align="top" alt=""> **[Tested Arabic Tools](directory/arabic/README.md)**<br>Arabic text, amounts in words, Hijri dates, Arabic search | 5 |

## Just ask

- "What changed between these two price lists?"
- "Make an invoice for this order."
- "We are three and paid for different things. Who owes whom?"
- "It is 3 pm in Baghdad. What time is that in Toronto next week?"

Write in your own language.

## Two forms

| | Text plugins | Skills with programs |
|---|---|---|
| What | Tables, steps and worked examples | Small Python programs for exact counting |
| Where | Claude's plugin directory | Claude Code and other agents |
| Count | 8 plugins | 65 skills: [full catalog](CATALOG.md) |

**Claude Code:**

```
/plugin marketplace add zaied11/tested-agent-skills
/plugin install tested-shop-tools@tested-agent-skills
```

## What you can rely on

- **Tested.** Every command in the instructions is run by the tests as it is written.
- **Private.** The programs make no network calls and write results to new files. Only `command-guard` changes a settings file, when you ask, and keeps the old one.
- **Yours.** Free, MIT license.

<details>
<summary>What is in each folder</summary>

| Folder | What is in it |
|---|---|
| [directory](directory/README.md) | The eight text plugins |
| [plugins](plugins) | The skills with programs |
| [more-pages](more-pages/README.md) | Five text pages kept beside the plugins |
| [downloads](downloads) | ZIP files |
| [tests](tests) | The tests |

</details>

---

<p align="center">
<a href="https://github.com/zaied11/tested-agent-skills/issues">Report a problem</a> · <a href="CONTRIBUTING.md">Contributing</a> · <a href="SECURITY.md">Security</a>
</p>
