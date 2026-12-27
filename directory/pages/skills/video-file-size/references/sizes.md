# Sizes of videos

For 30 frames a second, a wide picture (16:9), H.264 and sound with 128 kbit/s.

## What fits under a limit

"soft": fine for talks and screens, soft in fast scenes. "poor": blocks can be seen. "too long": it cannot work.

| Length | 10 MB | 16 MB | 25 MB | 50 MB | 100 MB | 200 MB | 500 MB | 1 GB | 2 GB |
|---|---|---|---|---|---|---|---|---|---|
| 0:30 | 720p | 1080p soft | 1080p | 1080p | 1080p | 1080p | 1080p | 1080p | 1080p |
| 1:00 | 540p soft | 720p soft | 1080p soft | 1080p | 1080p | 1080p | 1080p | 1080p | 1080p |
| 2:00 | 360p soft | 540p soft | 720p soft | 1080p soft | 1080p | 1080p | 1080p | 1080p | 1080p |
| 3:00 | 240p | 480p soft | 540p soft | 720p soft | 1080p soft | 1080p | 1080p | 1080p | 1080p |
| 5:00 | 240p poor | 240p | 360p soft | 540p soft | 720p | 1080p | 1080p | 1080p | 1080p |
| 10:00 | too long | 240p poor | 240p soft | 360p soft | 540p soft | 720p | 1080p | 1080p | 1080p |
| 15:00 | too long | too long | 240p poor | 240p | 540p soft | 720p soft | 1080p soft | 1080p | 1080p |
| 20:00 | too long | too long | too long | 240p soft | 360p soft | 540p soft | 1080p soft | 1080p | 1080p |
| 30:00 | too long | too long | too long | 240p poor | 240p | 540p soft | 720p soft | 1080p soft | 1080p |
| 45:00 | too long | too long | too long | too long | 240p soft | 360p soft | 720p soft | 720p | 1080p |
| 60:00 | too long | too long | too long | too long | 240p poor | 240p | 540p soft | 720p soft | 1080p soft |
| 90:00 | too long | too long | too long | too long | too long | 240p soft | 480p soft | 720p soft | 720p |
| 120:00 | too long | too long | too long | too long | too long | 240p poor | 360p soft | 540p soft | 720p soft |

## Bitrate for the picture, in kbit/s

| Length | 10 MB | 16 MB | 25 MB | 50 MB | 100 MB | 200 MB | 500 MB | 1 GB | 2 GB |
|---|---|---|---|---|---|---|---|---|---|
| 0:30 | 2,485 | 4,053 | 6,405 | 12,938 | 26,005 | 52,138 | 130,538 | 261,205 | 522,538 |
| 1:00 | 1,178 | 1,962 | 3,138 | 6,405 | 12,938 | 26,005 | 65,205 | 130,538 | 261,205 |
| 2:00 | 525 | 917 | 1,505 | 3,138 | 6,405 | 12,938 | 32,538 | 65,205 | 130,538 |
| 3:00 | 307 | 568 | 960 | 2,049 | 4,227 | 8,583 | 21,649 | 43,427 | 86,983 |
| 5:00 | 133 | 290 | 525 | 1,178 | 2,485 | 5,098 | 12,938 | 26,005 | 52,138 |
| 10:00 |  | 81 | 198 | 525 | 1,178 | 2,485 | 6,405 | 12,938 | 26,005 |
| 15:00 |  |  | 89 | 307 | 743 | 1,614 | 4,227 | 8,583 | 17,294 |
| 20:00 |  |  |  | 198 | 525 | 1,178 | 3,138 | 6,405 | 12,938 |
| 30:00 |  |  |  | 89 | 307 | 743 | 2,049 | 4,227 | 8,583 |
| 45:00 |  |  |  |  | 162 | 452 | 1,323 | 2,775 | 5,679 |
| 60:00 |  |  |  |  | 89 | 307 | 960 | 2,049 | 4,227 |
| 90:00 |  |  |  |  |  | 162 | 597 | 1,323 | 2,775 |
| 120:00 |  |  |  |  |  | 89 | 416 | 960 | 2,049 |

Formula: limit in MB × 8,000 × 0.98 ÷ seconds - 128. The 0.98 leaves a little room.

## Bitrate that a picture needs

| Picture | enough for talks and screens | good, also for movement |
|---|---|---|
| 2160p | 11,200 | 19,950 |
| 1440p | 5,000 | 8,850 |
| 1080p | 2,800 | 5,000 |
| 720p | 1,250 | 2,250 |
| 540p | 700 | 1,250 |
| 480p | 600 | 1,000 |
| 360p | 350 | 600 |
| 240p | 150 | 250 |

With 60 frames a second up to twice as much is needed, with 24 or 25 a fifth less. H.265 and AV1 need clearly less, often a third, but older devices cannot play them.
