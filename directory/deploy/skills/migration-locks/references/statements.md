# Statements of PostgreSQL migrations

Names of tables and columns are examples.

## DATA: something is gone afterwards

| Statement | What happens | Safer way |
|---|---|---|
| `DROP TABLE old_orders` | deletes the table and everything in it | rename it first, wait a release, then drop it |
| `TRUNCATE carts` | empties the table | make sure this is meant, and that a backup was restored once as a test |
| `DROP SCHEMA shop CASCADE` | deletes everything inside | take a backup and remove it by hand |
| `ALTER TABLE users DROP COLUMN phone` | deletes a column; the running app may still read it | first release an app that no longer uses it, drop the column in the next release |
| `DELETE FROM carts` | deletes every row | add WHERE, or say in a comment that all rows are meant |
| `UPDATE users SET active = true` | changes every row in one go and locks them | update in batches of a few thousand rows |

## FAIL: ends with an error when there are rows already

| Statement | What happens | Safer way |
|---|---|---|
| `ALTER TABLE users ADD COLUMN country text NOT NULL` | fails if the table already has rows | add it with a DEFAULT, or add it empty, fill it, then forbid NULL |

## LOCK: others have to wait

| Statement | What happens | Safer way |
|---|---|---|
| `ALTER TABLE users ADD COLUMN token uuid DEFAULT gen_random_uuid()` | rewrites the whole table, nobody can read or write meanwhile | add the column without a default, set the default separately, fill old rows in batches |
| `CREATE INDEX orders_date ON orders (created_at)` | blocks writing until the index is built | CREATE INDEX CONCURRENTLY, outside a transaction |
| `DROP INDEX orders_date` | waits for and blocks all queries on the table | DROP INDEX CONCURRENTLY, outside a transaction |
| `REINDEX TABLE orders` | blocks writing while it runs | REINDEX ... CONCURRENTLY |
| `ALTER TABLE orders ALTER COLUMN id TYPE bigint` | usually rewrites the whole table under a full lock | add a new column, copy in batches, switch the app, drop the old one |
| `ALTER TABLE users ALTER COLUMN email SET NOT NULL` | reads the whole table under a full lock | add CHECK (col IS NOT NULL) NOT VALID, VALIDATE it, then SET NOT NULL |
| `ALTER TABLE orders ADD CONSTRAINT orders_user FOREIGN KEY (user_id) REFERENCES users (id)` | checks every row while the table is locked | add it with NOT VALID, then VALIDATE CONSTRAINT in a second step |
| `ALTER TABLE users ADD CONSTRAINT users_email UNIQUE (email)` | builds an index while the table is locked | CREATE UNIQUE INDEX CONCURRENTLY, then ADD CONSTRAINT ... USING INDEX |
| `VACUUM FULL orders` | rewrites the table under a full lock | use plain VACUUM, or a tool such as pg_repack |
| `LOCK TABLE orders` | locks the table until the transaction ends | avoid it, or keep the transaction very short |

## APP: the app that is still working uses the old name or value

| Statement | What happens | Safer way |
|---|---|---|
| `ALTER TABLE users RENAME COLUMN name TO full_name` | the running version of the app still uses the old name | add the new name, let the app write both, remove the old one later |
| `ALTER TYPE status RENAME VALUE 'new' TO 'open'` | the running version of the app still uses the old value | release an app that knows both first |

`CONCURRENTLY` between `BEGIN` and `COMMIT` is a FAIL too: it does not work inside a transaction. Move it into a file of its own.

## Fine

| Statement | Why |
|---|---|
| `CREATE TABLE ...` | new and empty |
| `ALTER TABLE users ADD COLUMN phone text` | quick, whatever the size of the table |
| `ALTER TABLE users ADD COLUMN active boolean DEFAULT true` | quick from PostgreSQL 11 on, because the value is the same for all rows |
| `ALTER TABLE users ALTER COLUMN phone DROP NOT NULL` | quick |
| `ALTER TABLE users ALTER COLUMN name TYPE text` | quick when it was varchar |
| `CREATE INDEX CONCURRENTLY ...` | others go on writing; look afterwards whether the index is valid |
| `INSERT INTO ...` | locks only its own rows |
