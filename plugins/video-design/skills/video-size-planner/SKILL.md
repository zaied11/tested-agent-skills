---
name: video-size-planner
description: "Makes a video fit a size limit (email, messenger, an upload form) by working out bitrate and resolution, and can run ffmpeg until the file really fits. Use to compress a video to 25 MB or to send it over a slow connection."
---

# Video size planner

`scripts/video_size.py` turns "it must be under 25 MB" into the right settings. Python 3.9+; `ffmpeg` only to convert.

## Steps

1. Ask for the limit and check that it is current; limits of apps change. Leave a little room below it. `25MB`, `25 Mo` and
   `1,5GB` are understood.
2. With the file here: `python scripts/video_size.py --input talk.mp4 --target 25MB --run -o small.mp4`. It converts in two
   passes, measures the result and tries again if it is too large. The original is not touched.
3. Without the file, or without ffmpeg: `python scripts/video_size.py --length 12:30 --target 25MB` prints the settings and
   the commands for the user.
4. If the script says the quality will be poor, say it plainly and offer what helps most: cut the video, split it, or share a
   link instead.

`--vertical` cuts the middle out for phones (9:16). `--audio 64` is enough for speech. `--fps 30` halves a 60 fps recording.
