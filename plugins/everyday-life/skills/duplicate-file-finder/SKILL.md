---
name: duplicate-file-finder
description: "Finds files with identical content in a folder, even under different names, and shows how much space they waste. It never deletes. Use to tidy photos, downloads or backups, or when a disk is full."
---

# Duplicate file finder

`scripts/find_duplicates.py` compares content, not names. Python 3.9+, no packages.

## Steps

1. Run `python scripts/find_duplicates.py FOLDER`. For large folders add `--min-size 1MB` to start with what matters.
2. Give the total waste first, then the biggest groups. Each group marks one copy as `keep`: the oldest one, and among
   equals the one with the shortest path. When the user has a folder that should win, add `--prefer FOLDER/Photos`.
   `--out duplicates.xlsx` saves the whole list.
3. Let the user decide. When they say yes to the list, move the copies away instead of deleting them:
   `python scripts/find_duplicates.py FOLDER --move-to COPIES`. One file of every group stays, and
   `python scripts/find_duplicates.py --undo COPIES/moved.csv` puts everything back. The user deletes that folder later.

Never move a file out of a program's own folder, a cloud-sync folder or a backup without asking about that folder by name.
Folders of programs such as `node_modules`, `AppData` and `Library` are left out of the search.

## Limits

Only exact copies count. The same photo in another size or format is a different file. Links to the same file are not
duplicates and are left out.
