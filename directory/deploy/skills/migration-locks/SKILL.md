---
name: migration-locks
description: "Judges each statement of a PostgreSQL migration before anybody starts it: which one locks a table, loses data, fails on existing rows or breaks the app that is still working, with the safer way. Use before a deploy or to review a migration."
---

# Migration locks

A change to the database that takes a millisecond on your own computer can stop a shop for an hour, because every query waits behind it. The danger lies in the
kind of statement and in the size of the table.

## Steps

1. Take the SQL as it will reach the database. Tools such as Prisma, Django or Rails can print it: ask the user for that output if you only see their own
   language.
2. Ask how many rows the tables have, and whether the app is in use meanwhile. With a few thousand rows most locks are over in milliseconds. A table that is
   created in the same file is empty and harmless.
3. Look up every statement in `references/statements.md`. It has four kinds:
   - **DATA**: something is gone afterwards.
   - **FAIL**: the statement ends with an error when there are rows already.
   - **LOCK**: others have to wait until it is done.
   - **APP**: the app that is still working uses the old name or value.
4. Report DATA first. It needs a backup that was once restored as a test, and a clear yes from the user.
5. For LOCK and FAIL propose the safer way from the table or from the recipes below.
6. For APP plan two releases: first add the new thing and let the app use both, in a later release take the old one away.
7. Look at the frame: `SET lock_timeout = '5s';` at the beginning, because one waiting `ALTER TABLE` holds up every query behind it. `CONCURRENTLY` does not
   work between `BEGIN` and `COMMIT`: such a statement needs a file of its own.
8. This review starts nothing. The user starts the migration, first on a copy.

## Recipes

A column that must not be empty, on a table that has rows:

```sql
ALTER TABLE users ADD COLUMN country text;
-- fill the old rows in groups of a few thousand:
UPDATE users SET country = 'unknown' WHERE id BETWEEN 1 AND 5000;
ALTER TABLE users ADD CONSTRAINT country_set CHECK (country IS NOT NULL) NOT VALID;
ALTER TABLE users VALIDATE CONSTRAINT country_set;
```

After that `ALTER TABLE users ALTER COLUMN country SET NOT NULL;` is quick from PostgreSQL 12 on, because the check has proved it already. Then the check can go.

A link between two tables, without blocking either:

```sql
ALTER TABLE orders ADD CONSTRAINT orders_user FOREIGN KEY (user_id) REFERENCES users (id) NOT VALID;
ALTER TABLE orders VALIDATE CONSTRAINT orders_user;
```

A value that may exist only once:

```sql
CREATE UNIQUE INDEX CONCURRENTLY users_email ON users (email);
ALTER TABLE users ADD CONSTRAINT users_email UNIQUE USING INDEX users_email;
```

## Example

```sql
ALTER TABLE users ADD COLUMN country text NOT NULL;
CREATE INDEX orders_date ON orders (created_at);
ALTER TABLE users RENAME COLUMN name TO full_name;
```

`users` has 80,000 rows, `orders` has 12 million, and the app is in use.

- Line 1, **FAIL**: there are rows without a country. Add the column empty, fill it, then forbid empty values, as in the first recipe.
- Line 2, **LOCK**: nobody can place an order until the index is built, and with 12 million rows that takes minutes. `CREATE INDEX CONCURRENTLY`, in a file of
  its own.
- Line 3, **APP**: the version that is still working asks for `name` and gets an error. Add `full_name`, let the app write both, take `name` away in the next
  release.

## Limits

PostgreSQL only. MySQL, SQLite and SQL Server lock in other ways. This page does not know the size of your tables, triggers, or indexes that exist already.
