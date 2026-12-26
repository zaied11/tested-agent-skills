---
name: subtitle-fixer
description: "Checks and repairs subtitle files (SRT, VTT) in any language and old encoding: overlaps, text too fast to read, long lines, wrong numbers, and timing that is early, late or drifting. Use for films, courses and online videos."
---

# Subtitle fixer

`scripts/fix_srt.py` finds what disturbs viewers and repairs what can be repaired without changing words. It reads `.srt`,
`.vtt`, `.ass` and `.sbv` files in any encoding. Python 3.9+, no packages.

## Steps

1. Look first: `python scripts/fix_srt.py film.srt`. For an old file it shows a line as it was read. If that is no
   language, try the other encodings it names, such as `--encoding koi8-r`.
2. Repair: `python scripts/fix_srt.py film.srt -o fixed.srt`. It renumbers, removes overlaps and empty entries, gives fast
   lines more time where there is room, and breaks long lines in the middle. Write `-o fixed.vtt` for web players.
3. Wrong timing:
   - always early or late by the same time: `--shift 1.5` (later) or `--shift -0.8` (earlier)
   - right at the start and wrong at the end: note two moments, one near the start and one near the end, and run
     `--sync 00:00:12,000=00:00:14,500 01:20:05,000=01:23:20,000` (time in the file = time in the video)
4. Translation, without losing a line or a time:
   - `python scripts/fix_srt.py film.srt --texts texts.txt` writes the words, one numbered line for each subtitle.
   - Translate the lines in groups of about 50. Keep the number and `|` at the start; ` / ` marks a new line on the screen.
   - `python scripts/fix_srt.py film.srt --translated texts.es.txt -o film.es.srt` puts them back. It names every number that
     is missing, so nothing is lost silently.
5. `--drop-sounds` leaves out notes such as [door closes], (laughs), ♪ and speakers' names in capitals.
6. Whatever is still listed as too fast needs a shorter text. Offer shorter wording that keeps the meaning, and let the user
   approve it.

The limits follow the writing, for adults:

| Writing | Characters a second | Characters a line |
|---|---|---|
| most alphabets, also Arabic and Hebrew | 20 | 42 |
| Hindi and related | 22 | 42 |
| Thai | 17 | 35 |
| Korean | 12 | 16 |
| Chinese | 9 | 16 |
| Japanese | 7 | 16 |

Vowel signs above and below letters are not counted. Change the limits with `--cps` and `--line`: 15 a second suits children in
most languages, and film distributors ask for less in Japanese (4 a second, 13 a line).
