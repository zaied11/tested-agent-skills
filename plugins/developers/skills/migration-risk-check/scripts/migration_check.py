#!/usr/bin/env python3
"""Name risky statements in PostgreSQL migrations.

  python migration_check.py migrations/        a folder, or one .sql file
"""
import argparse
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
T = r'(?:ONLY\s+)?((?:"[^"]+"|\w+)(?:\.(?:"[^"]+"|\w+))?)'
ALTER = rf"^ALTER TABLE (?:IF EXISTS )?{T}"
VOLATILE = r"random\(|gen_random_uuid\(|uuid_generate|clock_timestamp\(|nextval\("
RULES = [
    ("DATA", r"^DROP TABLE (?:IF EXISTS )?()", "deletes the table and everything in it", "rename it first, wait a release, then drop it"),
    ("DATA", r"^TRUNCATE (?:TABLE )?" + T, "empties the table", "make sure this is meant, and that a backup was restored once as a test"),
    ("DATA", r"^(?:DROP DATABASE|DROP SCHEMA)()", "deletes everything inside", "take a backup and remove it by hand"),
    ("DATA", ALTER + r".*\bDROP (?:COLUMN )?(?!CONSTRAINT|DEFAULT|NOT|EXPRESSION|IDENTITY)(?:IF EXISTS )?[\"\w]+", "deletes a column; the running app may still read it", "first release an app that no longer uses it, drop the column in the next release"),
    ("DATA", rf"^DELETE FROM {T}(?!.*\bWHERE\b)", "deletes every row", "add WHERE, or say in a comment that all rows are meant"),
    ("DATA", rf"^UPDATE {T}(?!.*\bWHERE\b)", "changes every row in one go and locks them", "update in batches of a few thousand rows"),
    ("FAIL", ALTER + r".*\bADD (?:COLUMN )?(?!CONSTRAINT)(?:IF NOT EXISTS )?[\"\w]+ (?:(?!\bADD\b).)*\bNOT NULL\b(?<!DEFAULT NOT NULL)", "fails if the table already has rows", "add it with a DEFAULT, or add it empty, fill it, then forbid NULL"),
    ("LOCK", ALTER + rf".*\bADD (?:COLUMN )?.*\bDEFAULT\b[^,]*(?:{VOLATILE})", "rewrites the whole table, nobody can read or write meanwhile", "add the column without a default, set the default separately, fill old rows in batches"),
    ("LOCK", r"^CREATE (?:UNIQUE )?INDEX (?!CONCURRENTLY)(?:IF NOT EXISTS )?(?:[\"\w]+ )?ON " + T, "blocks writing until the index is built", "CREATE INDEX CONCURRENTLY, outside a transaction"),
    ("LOCK", r"^DROP INDEX (?!CONCURRENTLY)()", "waits for and blocks all queries on the table", "DROP INDEX CONCURRENTLY, outside a transaction"),
    ("LOCK", r"^REINDEX (?!.*CONCURRENTLY)()", "blocks writing while it runs", "REINDEX ... CONCURRENTLY"),
    ("LOCK", ALTER + r".*\bALTER (?:COLUMN )?[\"\w]+ (?:SET DATA )?TYPE\b(?!\s+text\b)", "usually rewrites the whole table under a full lock", "add a new column, copy in batches, switch the app, drop the old one"),
    ("LOCK", ALTER + r".*\bSET NOT NULL\b", "reads the whole table under a full lock", "add CHECK (col IS NOT NULL) NOT VALID, VALIDATE it, then SET NOT NULL"),
    ("LOCK", ALTER + r".*\bADD (?:CONSTRAINT [\"\w]+ )?(?:FOREIGN KEY|CHECK)\b(?!.*\bNOT VALID\b)", "checks every row while the table is locked", "add it with NOT VALID, then VALIDATE CONSTRAINT in a second step"),
    ("LOCK", ALTER + r".*\bADD (?:CONSTRAINT [\"\w]+ )?(?:UNIQUE|PRIMARY KEY)\b(?!.*\bUSING INDEX\b)", "builds an index while the table is locked", "CREATE UNIQUE INDEX CONCURRENTLY, then ADD CONSTRAINT ... USING INDEX"),
    ("LOCK", r"^(?:VACUUM (?:\(.*\bFULL\b.*\)|FULL)|CLUSTER)()", "rewrites the table under a full lock", "use plain VACUUM, or a tool such as pg_repack"),
    ("LOCK", r"^LOCK (?:TABLE )?" + T, "locks the table until the transaction ends", "avoid it, or keep the transaction very short"),
    ("APP", ALTER + r".*\bRENAME (?:COLUMN |TO |[\"\w]+ TO )", "the running version of the app still uses the old name", "add the new name, let the app write both, remove the old one later"),
    ("APP", r"^ALTER TYPE [\"\w.]+ (?:RENAME VALUE|DROP)()", "the running version of the app still uses the old value", "release an app that knows both first"),
]
STRONG = r"^ALTER TABLE|^DROP |^TRUNCATE|^LOCK"


def statements(text):
    """(line, statement) with comments and the content of strings removed."""
    blank = lambda m: re.sub(r"[^\n]", " ", m[0])
    text = re.sub(r"--[^\n]*|/\*.*?\*/", blank, re.sub(r"'(?:[^']|'')*'", lambda m: "'" + re.sub(r"[^\n]", "x", m[0][1:-1]) + "'", re.sub(r"(\$\w*\$).*?\1", blank, text, flags=re.S)), flags=re.S)
    at = 0
    for part in text.split(";"):
        lead = len(part) - len(part.lstrip())
        if part.strip():
            yield text.count("\n", 0, at + lead) + 1, " ".join(part.split())
        at += len(part) + 1


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("path", type=Path)
    a = p.parse_args()
    if not a.path.exists():
        sys.exit(f"error: {a.path} does not exist")
    files = sorted(a.path.rglob("*.sql")) if a.path.is_dir() else [a.path]
    total, name = 0, lambda t: (t or "").replace('"', "").split(".")[-1].lower()
    for f in files:
        found, fresh, inside, strong, patient = [], set(), False, False, False
        for line, s in statements(f.read_text(encoding="utf-8-sig", errors="replace")):
            if m := re.match(rf"CREATE (?:TEMP(?:ORARY)? |UNLOGGED )?TABLE (?:IF NOT EXISTS )?{T}", s, re.I):
                fresh.add(name(m[1]))
            if re.match(r"(?:BEGIN|START TRANSACTION)\b", s, re.I):
                inside = True
            if re.match(r"(?:COMMIT|END|ROLLBACK)\b", s, re.I):
                inside = False
            patient |= bool(re.match(r"SET (?:LOCAL |SESSION )?lock_timeout", s, re.I))
            if inside and re.search(r"\bCONCURRENTLY\b", s, re.I):
                found.append((line, "FAIL", s, "CONCURRENTLY does not work inside BEGIN ... COMMIT", "move it into its own file without a transaction"))
            for kind, rx, why, better in RULES:
                m = re.search(rx, s, re.I)
                if not m or name(m[1] if m.lastindex else "") in fresh:
                    continue
                if kind == "FAIL" and re.search(r"\bDEFAULT\b|\bGENERATED\b", s, re.I):
                    continue
                found.append((line, kind, s, why, better))
                strong |= bool(re.match(STRONG, s, re.I))
        total += len(found)
        if found:
            print(f"\n{f}")
            for line, kind, s, why, better in found:
                print(f"  line {line}  {kind}  {s[:90]}{'...' if len(s) > 90 else ''}\n      {why}\n      safer: {better}")
            if strong and not patient:
                print("  note: start with SET lock_timeout = '5s'; without it one waiting ALTER can hold up every other query")
    print(f"\n{len(files)} files, {total} risky statements")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
