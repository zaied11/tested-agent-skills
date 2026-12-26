---
name: youtube-chapters
description: "Makes chapter timestamps for a YouTube video from its subtitles, in any language, and checks that YouTube will accept them (start at 0:00, three or more, ten seconds each). Use for video descriptions of talks, courses and vlogs."
---

# YouTube chapters

`scripts/chapters.py` shows a subtitle file as a readable outline and checks finished chapters. Python 3.9+, no packages.

## Steps

1. With subtitles: `python scripts/chapters.py outline video.srt` prints the text in blocks with their start times. YouTube
   Studio can export the subtitles. Without a file, let the user open "Show transcript" under the video, copy all of it with
   the times and save it as `transcript.txt`; the script reads that too.
2. Read the outline and choose the places where the topic really changes. Five to ten chapters suit most videos.
3. Write one line per chapter: `2:15 Why the first try failed`. Titles say what the viewer gets, in under 50 characters, in
   the language of the video, without numbering.
4. Save them and run `python scripts/chapters.py check chapters.txt --length 12:30`. Fix everything it names.
5. Give the user the finished block to paste into the description.

Use only times that appear in the subtitles; never estimate a time. YouTube turns chapters off for channels with an active
strike.
