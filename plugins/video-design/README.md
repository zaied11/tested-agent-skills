# Tested Video and Design Tools

For people who publish videos, pages and pictures. Each program measures one thing that is hard to judge by eye, such
as reading speed, sharpness on paper or contrast.

## Skills

- **subtitle-fixer**: Subtitles that overlap, run too fast or drift, in any language
- **video-size-planner**: Makes a video fit under a size limit
- **youtube-chapters**: Chapters that YouTube accepts
- **print-size-check**: Whether a photo is sharp enough for a print size
- **color-contrast-fixer**: Makes text readable on its background
- **brand-palette-maker**: A full, readable color scale from one brand color
- **page-seo-check**: What search engines and link previews miss on a page

## Try asking

- "The subtitles in this file start on time and end two seconds late. Fix them."
- "Make this video smaller than 25 MB."
- "Is this photo sharp enough for an A3 print?"
- "Is light gray text on white readable? Give me the closest color that passes."

## How it works

Every skill is a page of instructions and a small Python program. Claude reads the instructions, prepares your text or file,
runs the program and explains the result. You can read all of it: nothing is compiled or hidden.

## What it runs, sends and stores

- It runs its own Python programs. They need Python 3.9 or later and no packages.
- It sends nothing. The programs make no network connections, and nothing is collected.
- It reads only the files you name, and writes a new file only when the task needs one. Your original stays as it is.
- `video-size-planner` starts `ffmpeg` and `ffprobe` if they are installed and you ask it to convert a video.

## Good to know

- Limits of apps and search engines change. Check the current limit first.

## If something goes wrong

- `python` is not found: use `python3`, or install Python 3.9 or later.
- "The file is not UTF-8 text": save it again as UTF-8. In Excel choose CSV UTF-8.
- Anything else: [open an issue](https://github.com/zaied11/tested-agent-skills/issues/new) and paste the message. Leave out private data. To report a security
  problem, write only that you found one, and you will get a private way to send the details.

## Install in Claude Code

```
/plugin install tested-video-design-tools --marketplace zaied11/tested-agent-skills
```

## License

MIT. This is independent work, not affiliated with Anthropic. "Tested" means tested by the author: the tests are in the
[repository](https://github.com/zaied11/tested-agent-skills).
