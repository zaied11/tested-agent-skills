# Text editions for the Claude directory

The plugin directory inside Claude takes programs only from organizations that Anthropic has verified. From everybody else it takes text, JSON, YAML and
pictures. This folder holds editions that keep to this rule: rules, tables and checked examples. The versions with programs are in [plugins/](../plugins).

- [world/](world): seven skills for every country, such as time zones, recipe measures, bank details and QR codes
- [checks/](checks): ten second looks at work that an AI has done, such as sources, plans, code changes and web pages
- [arabic/](arabic): five skills for Arabic, such as amounts in words and Hijri dates

`python make_world_tables.py`, `python make_check_tables.py` and `python make_tables.py` rebuild the tables. `tests/test_world_edition.py`,
`tests/test_checks_edition.py` and `tests/test_directory.py` check that they are up to date, that whoever follows only the written rules gets the same results as
the programs and databases, and that nothing but text and pictures is in here.
