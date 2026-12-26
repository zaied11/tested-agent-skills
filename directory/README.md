# Text edition for the Claude directory

The plugin directory inside Claude takes programs only from organizations that Anthropic has verified. This folder holds
an edition for it that is plain text: rules, tables and checked examples. The versions with programs are in
[plugins/](../plugins). The reader for Saudi invoice codes is only there, because it needs a program.

`python make_tables.py` rebuilds the tables from the programs. `tests/test_directory.py` checks that they are up to date, that
the written rules give the same results as the programs, and that nothing but text and pictures is in here.
