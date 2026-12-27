---
name: video-file-size
description: "Says which bitrate and picture size make a video fit a limit, such as 25 MB for a mail, before hours are lost with trying. With tables from 30 seconds to two hours. Use when a video is too large for a mail, a messenger or an upload form."
---

# Video file size

The size of a video hangs on only two numbers: how long it is, and how many bits a second it gets. The picture size decides only whether it looks good with them.

**Size in MB = (bitrate of the picture + bitrate of the sound) × seconds ÷ 8,000**, with bitrates in kbit/s.

## Steps

1. Ask for the length, the limit, and what can be seen: a talk, a screen, or sport. Limits of apps change, so the user should look at the present one.
2. A mail makes every attachment about a third larger. For a limit of 25 MB plan 18 MB.
3. Look into the first table of `references/sizes.md`: length and limit give the picture size.
4. Take the bitrate from the second table, or work it out: limit in MB × 8,000 × 0.98 ÷ seconds, minus the sound.
5. The sound: 128 kbit/s with music, 64 is enough for speech. In a short video that hardly counts, in a long one it helps a lot.
6. If the table says "poor" or "too long", say it plainly and offer what helps more than any setting: cut the video, make two parts, or send a link.
7. Tell the user where the numbers go, and that the original stays.

What helps, from much to little: cut the beginning and the end; make the picture smaller; 30 instead of 60 frames a second; H.265 instead of H.264, if the other
side can play it.

## Where the numbers go

- **HandBrake** (free, for Windows, Mac and Linux): in Dimensions the picture size, in Video "Avg Bitrate (kbps)" with multi-pass encoding, in Audio the bitrate
  of the sound.
- **In a phone or a video editor** there is often only a picture size and "quality". Take the size from the table, export one minute, and multiply its size by
  the length.

## Example

A talk of 12:30 has to go into a form that takes 25 MB.

- 12:30 are 750 seconds. 25 × 8,000 × 0.98 ÷ 750 = 261 kbit/s for everything.
- With 64 for the sound 197 are left for the picture. The third table says: 240p is good enough with 150 to 250, 360p needs 350. So only **240p**, which is
  small on a computer.
- Better: the first two minutes are only the greeting. 10:30 are 630 seconds: 311 kbit/s, 247 for the picture. Still 240p, but clean.
- Best: ask whether a link is allowed. If the video may be 100 MB, 100 × 8,000 × 0.98 ÷ 750 - 128 = 917 kbit/s are enough for 540p.

What to say: "25 MB are very little for twelve minutes. It works in 240p, where a face can be seen but text cannot be read. If your slides matter, send a link."

## Limits

The tables are for a wide picture and 30 frames a second. A picture that hardly moves looks good with half of it, and a football match needs more. Whether the
result is good enough, only looking at it shows.
