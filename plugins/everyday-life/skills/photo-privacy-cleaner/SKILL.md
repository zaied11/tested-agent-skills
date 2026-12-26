---
name: photo-privacy-cleaner
description: "Shows and removes the hidden data in photos (GPS location, date, phone model, edits) without touching a pixel. Use before posting, selling or sending JPEG, PNG or WebP photos, or to see what a photo gives away."
---

# Photo privacy cleaner

`scripts/clean_photo.py` writes a copy of a photo without its hidden data. The picture itself is not compressed again.
Python 3.9+, no packages.

## Steps

1. To look only: `python scripts/clean_photo.py photo.jpg --check`.
2. To clean a file or a whole folder: `python scripts/clean_photo.py photos/ -o clean/`. The originals stay as they are.
3. Tell the user what was found in plain words ("the exact place where the photo was taken"), and that the copies are clean.
   Do not print the coordinates unless they ask.

Rotation and color profile are kept, because without them the photo would look different.

## Limits

It removes data stored beside the picture. It cannot hide what the picture shows: faces, house numbers, screens or a
reflection. HEIC photos from an iPhone must be exported as JPEG first.
