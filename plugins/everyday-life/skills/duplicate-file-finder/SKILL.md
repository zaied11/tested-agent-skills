---
name: duplicate-file-finder
description: "Finds files with identical content in a folder, even under different names, and shows how much space they waste. It never deletes. Use to tidy photos, downloads or backups, or for البحث عن الملفات المكررة."
---

# Duplicate file finder

`scripts/find_duplicates.py` compares content, not names. Python 3.9+, no packages.

## Steps

1. Run `python scripts/find_duplicates.py FOLDER`. For large folders add `--min-size 1MB` to start with what matters.
2. Give the total waste first, then the biggest groups. Each group marks one copy as `keep`: the oldest one, and among
   equals the one with the shortest path.
3. Let the user decide. If they ask you to delete, show the exact list first and move the files to the bin or to a
   separate folder rather than deleting them for good.

Never remove a file from a program's own folder, a cloud-sync folder or a backup without asking about that folder by name.

## Limits

Only exact copies count. The same photo in another size or format is a different file. Links to the same file are not
duplicates and are left out.
