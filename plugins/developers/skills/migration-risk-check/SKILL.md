---
name: migration-risk-check
description: "Reads PostgreSQL migrations before they run and names statements that lock tables, lose data, fail on existing rows or break the running app, with the safer way. Use before a deploy, or لفحص مخاطر تعديل قاعدة البيانات."
---

# Migration risk check

`scripts/migration_check.py` reads the SQL and explains each danger with a safer version. It never connects to a database.
Python 3.9+, no packages.

## Steps

1. Run `python scripts/migration_check.py migrations/` or name one `.sql` file. For Prisma, Django and similar tools, let the
   tool print its SQL first.
2. Ask how large the tables are. On a table with a few thousand rows most locks last milliseconds; on millions they stop the
   app. Tables created in the same file are left out on purpose.
3. Take `DATA` lines first: they can lose data. Require a tested backup and the user's clear yes.
4. For `LOCK` lines offer the safer version from the script. For `APP` lines plan two releases: first add the new thing and
   let the app use both, later remove the old one.
5. Never run a migration yourself on a production database.

## Limits

PostgreSQL only. It judges statements one by one and cannot see how long your table is, what a trigger does or whether an
index already exists.
