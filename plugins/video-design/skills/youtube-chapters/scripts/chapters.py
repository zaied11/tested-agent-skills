#!/usr/bin/env python3
"""Outline a subtitle file, and check YouTube chapters.

  python chapters.py outline video.srt --every 45          .srt, .vtt, .sbv, or the transcript copied from the page of a video
  python chapters.py check chapters.txt --length 12:30
"""
import argparse
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from files import read

STAMP = re.compile(r"^\s*[(\[]?((?:\d{1,2}:)?\d{1,3}:\d{2})[)\]]?\s*(?:[-–—:|.]\s*)?(.*)$")


def seconds(text):
    total = 0
    for x in text.split(":"):
        total = total * 60 + int(x)
    return total


def show(t, long=False):
    return f"{t // 3600}:{t // 60 % 60:02}:{t % 60:02}" if t >= 3600 or long else f"{t // 60}:{t % 60:02}"


def outline(path, every):
    text = read(path)
    cues = re.findall(r"(?:(\d+):)?(\d{1,2}):(\d{2})[,.]\d+\s*(?:-->|,)\s*(?:(\d+):)?(\d{1,2}):(\d{2})[,.]\d+[^\n]*\n(.*?)(?=\n\s*\n|\Z)", text, re.S)
    if not cues:  # a transcript: a time, then the words, on the same line or below
        parts = re.split(r"(?m)^\s*[(\[]?((?:\d{1,2}:)?\d{1,3}:\d{2})[)\]]?(?=\s|$)", text)
        times = [divmod(seconds(t), 60) for t in parts[1::2]]
        ends = [*times[1:], times[-1]] if times else []
        cues = [(0, m, s, 0, *end, re.sub(r"^\s*\d+ (?:hours?|minutes?|seconds?)(?:, \d+ \w+)*", "", words)) for (m, s), end, words in zip(times, ends, parts[2::2])]
    if not cues:
        sys.exit("error: no subtitles found. Export an .srt or .vtt file, or copy the transcript with its times into a text file")
    block, start, last, end = [], None, "", 0
    for h, m, s, h2, m2, s2, words in cues:
        at = int(h or 0) * 3600 + int(m) * 60 + int(s)
        words = " ".join(re.sub(r"<[^>]+>|\{[^}]*\}", "", words).split())
        pause = at - end
        if block and (at - start >= every or pause >= 3 and at - start >= 15):
            print(f"{show(start)}  {' '.join(block)}")
            if pause >= 3:
                print(f"        (pause of {pause} s)")
            block, start = [], None
        start = at if start is None else start
        if words and words != last:
            block.append(words)
        last, end = words, int(h2 or 0) * 3600 + int(m2) * 60 + int(s2)
    if block:
        print(f"{show(start)}  {' '.join(block)}")
    print(f"\nthe last subtitle ends at {show(end)}")


def check(path, length):
    found = []
    for line in read(path).splitlines():
        if m := STAMP.match(re.sub(r"(?<=\d)：(?=\d)", ":", line)):
            found.append((seconds(m[1]), m[2].strip()))
    bad, tips = [], []
    if len(found) < 3:
        bad.append(f"only {len(found)} chapters; YouTube needs at least three")
    if found and found[0][0]:
        bad.append(f"the first chapter starts at {show(found[0][0])}; it must be 0:00")
    ends = [t for t, _ in found[1:]] + ([length] if length else [])
    for (t, title), end in zip(found, ends):
        if end <= t:
            bad.append(f"{show(t)} {title}: the next time, {show(end)}, is not later")
        elif end - t < 10:
            bad.append(f"{show(t)} {title}: only {end - t} seconds long; ten are needed")
    names = [x.lower() for _, x in found]
    for t, title in found:
        if not title:
            bad.append(f"{show(t)}: no title")
        elif len(title) > 50:
            tips.append(f"{show(t)}: the title has {len(title)} characters and will be cut off")
        elif names.count(title.lower()) > 1:
            tips.append(f"{show(t)}: '{title}' is used more than once")
    for x in bad:
        print(f"WRONG  {x}")
    for x in tips:
        print(f"tip    {x}")
    if not bad:
        long = found[-1][0] >= 3600
        print("Ready to paste:\n" if not tips else "\nWorks, and can be pasted:\n")
        print("\n".join(f"{show(t, long)} {title}" for t, title in found))
    sys.exit(1 if bad else 0)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="job", required=True)
    o = sub.add_parser("outline")
    o.add_argument("file")
    o.add_argument("--every", type=int, default=45, help="seconds in a block")
    c = sub.add_parser("check")
    c.add_argument("file")
    c.add_argument("--length", type=seconds, help="length of the video, such as 12:30")
    a = p.parse_args()
    outline(a.file, a.every) if a.job == "outline" else check(a.file, a.length)


if __name__ == "__main__":
    main()
