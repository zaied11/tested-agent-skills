---
name: openapi-breaking-changes
description: "Compares two versions of an OpenAPI file and lists what would break existing apps: removed endpoints or fields, new required inputs, changed types. Use before releasing an API, or لاكتشاف التغييرات التي تكسر واجهة API."
---

# OpenAPI breaking changes

`scripts/openapi_diff.py` compares the old and the new description from the point of view of an app that is already
installed. Python 3.9+; JSON needs no packages, YAML needs `pip install pyyaml`.

## Steps

1. Get both versions, for example `git show main:openapi.json > old.json`.
2. Run `python scripts/openapi_diff.py old.json new.json`. It ends with an error when something breaks, so it also works as a
   check on every push.
3. For each `BREAKS` line choose with the user: keep the old behavior next to the new one, make the new input optional, or
   release it under a new version. Mobile apps are the hard case, because old versions stay installed for months.
4. `RISK` lines depend on how careful the apps are, for example a new value in a list of known values. Check the client code.

## Limits

It compares the descriptions. If the description does not match what the server does, the result is wrong as well. Changes in
meaning, such as a price that now includes tax, are invisible to it: ask about them.
