---
name: subtitle-fixer
description: "Checks and repairs subtitle files (SRT, VTT): overlaps, text that is too fast to read, long lines, wrong numbers, and timing that is early, late or drifting. Use for any video, or لإصلاح ملفات الترجمة ومزامنتها."
---

# Subtitle fixer

`scripts/fix_srt.py` finds what disturbs viewers and repairs what can be repaired without changing words. Python 3.9+, no
packages.

## Steps

1. Look first: `python scripts/fix_srt.py film.srt`.
2. Repair: `python scripts/fix_srt.py film.srt -o fixed.srt`. It renumbers, removes overlaps and empty entries, gives fast
   lines more time where there is room, and breaks long lines in the middle. Write `-o fixed.vtt` for web players.
3. Wrong timing:
   - always early or late by the same time: `--shift 1.5` (later) or `--shift -0.8` (earlier)
   - right at the start and wrong at the end: note two moments, one near the start and one near the end, and run
     `--sync 00:00:12,000=00:00:14,500 01:20:05,000=01:23:20,000` (time in the file = time in the video)
4. Whatever is still listed as too fast needs a shorter text. Offer shorter wording that keeps the meaning, and let the user
   approve it.

Reading speed counts letters without Arabic or Hebrew vowel marks. The defaults, 20 characters a second and 42 a line, suit
adults; use `--cps 15` for children.
