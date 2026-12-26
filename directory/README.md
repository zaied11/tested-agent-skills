# Text editions for the Claude directory

The plugin directory inside Claude takes programs only from organizations that Anthropic has verified. This folder holds
editions for it that are plain text: rules, tables and checked examples. The versions with programs are in
[plugins/](../plugins).

- [world/](world): seven skills for every country, such as time zones, recipe measures, bank details and QR codes
- [arabic/](arabic): five skills for Arabic, such as amounts in words and Hijri dates

`python make_world_tables.py` and `python make_tables.py` rebuild the tables. `tests/test_world_edition.py` and
`tests/test_directory.py` check that they are up to date, that whoever follows only the written rules gets the same results as
the programs and databases, and that nothing but text and pictures is in here.
