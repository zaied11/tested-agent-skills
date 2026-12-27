# Text editions for the Claude directory

The plugin directory inside Claude takes programs only from organizations that Anthropic has verified. From everybody else it takes text, JSON, YAML and
pictures. This folder holds editions that keep to this rule: rules, tables and checked examples. The versions with programs are in [plugins/](../plugins).

- [world/](world): seven skills for every country, such as time zones, recipe measures, bank details and QR codes
- [checks/](checks): ten second looks at work that an AI has done, such as sources, plans, code changes and web pages
- [arabic/](arabic): five skills for Arabic, such as amounts in words and Hijri dates

`python make_world_tables.py`, `python make_check_tables.py` and `python make_tables.py` rebuild the tables. `tests/test_world_edition.py`,
`tests/test_checks_edition.py` and `tests/test_directory.py` check that they are up to date, that whoever follows only the written rules gets the same results as
the programs and databases, and that nothing but text and pictures is in here.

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
