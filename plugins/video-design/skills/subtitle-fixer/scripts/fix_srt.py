#!/usr/bin/env python3
"""Check and repair subtitles.

  python fix_srt.py film.srt                         only look
  python fix_srt.py film.srt -o fixed.srt            repair (or -o fixed.vtt)
  python fix_srt.py film.srt -o fixed.srt --shift -1.5
  python fix_srt.py film.srt -o fixed.srt --sync 00:00:12,000=00:00:14,500 01:20:05,000=01:23:20,000
"""
import argparse
import re
import sys
import unicodedata

sys.stdout.reconfigure(encoding="utf-8")
TIME = r"(?:(\d+):)?(\d{1,2}):(\d{1,2})[,.](\d{1,3})"
ARROW = re.compile(rf"^\s*{TIME}\s*-->\s*{TIME}")
GAP, SHORT, LONG = 40, 800, 7500


def ms(h, m, s, f):
    return ((int(h or 0) * 60 + int(m)) * 60 + int(s)) * 1000 + int(f.ljust(3, "0"))


def clock(t, vtt=False):
    t = max(int(t), 0)
    return f"{t // 3600000:02}:{t // 60000 % 60:02}:{t // 1000 % 60:02}{'.' if vtt else ','}{t % 1000:03}"


def read(path):
    raw = open(path, "rb").read()
    try:
        text = raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig")
    except UnicodeDecodeError:
        high = [b for b in raw if b > 127]
        text = raw.decode("cp1256" if sum(0xC1 <= b <= 0xED for b in high) > 0.9 * len(high) else "cp1252", errors="replace")
    lines, cues, numbers = text.replace("\r\n", "\n").replace("\r", "\n").split("\n"), [], []
    at = [i for i, x in enumerate(lines) if ARROW.match(x)]
    for i, j in zip(at, [*at[1:], None]):
        g = ARROW.match(lines[i]).groups()
        body = lines[i + 1:j]
        if j is not None and body and re.fullmatch(r"\s*\d+\s*", body[-1]) and (len(body) == 1 or not body[-2].strip() or lines[i - 1].strip().isdigit()):
            body.pop()
        numbers.append(lines[i - 1].strip() if i else "")
        cues.append([ms(*g[:4]), ms(*g[4:]), "\n".join(x.strip() for x in body if x.strip())])
    return cues, numbers


def visible(text):
    text = re.sub(r"<[^>]+>|\{[^}]*\}", "", text)
    return sum(1 for c in text.replace("\n", " ") if unicodedata.category(c) not in ("Mn", "Cf"))


def wrap(text, limit):
    """Two balanced lines when a line is too long and dialogue dashes do not fix the layout."""
    lines = text.split("\n")
    if all(visible(x) <= limit for x in lines) or any(x.lstrip().startswith(("-", "–")) for x in lines) or "<" in text:
        return text
    words = " ".join(lines).split()
    cuts = [(max(visible(" ".join(words[:i])), visible(" ".join(words[i:]))), i) for i in range(1, len(words))]
    best = min(cuts, default=(limit + 1, 0))
    return f"{' '.join(words[:best[1]])}\n{' '.join(words[best[1]:])}" if best[0] <= limit else text


def problems(cues, cps, limit):
    out = []
    for i, (a, b, text) in enumerate(cues, 1):
        say = lambda x: out.append((i, a, x))
        if b <= a:
            say("ends before it starts")
            continue
        if i < len(cues) and b > cues[i][0]:
            say(f"overlaps the next one by {(b - cues[i][0]) / 1000:.2f} s" if cues[i][0] >= a else "is out of order")
        if not text:
            say("is empty")
            continue
        speed = visible(text) / ((b - a) / 1000)
        if speed > cps:
            say(f"too fast to read: {speed:.0f} characters a second")
        elif b - a < SHORT:
            say(f"on screen for only {(b - a) / 1000:.2f} s")
        elif b - a > LONG:
            say(f"on screen for {(b - a) / 1000:.1f} s")
        if max(map(visible, text.split("\n"))) > limit:
            say(f"a line has {max(map(visible, text.split(chr(10))))} characters")
        if text.count("\n") > 1:
            say(f"has {text.count(chr(10)) + 1} lines")
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("-o", "--out")
    p.add_argument("--shift", type=float, default=0, help="seconds to add to every time")
    p.add_argument("--sync", nargs=2, metavar="FILE=VIDEO", help="two moments: time in the file = time in the video")
    p.add_argument("--cps", type=float, default=20, help="characters a second a viewer can read")
    p.add_argument("--line", type=int, default=42, help="characters in a line")
    a = p.parse_args()
    cues, numbers = read(a.file)
    if not cues:
        sys.exit("error: no subtitles found in this file")
    before = problems(cues, a.cps, a.line)
    wrong = numbers != [str(i) for i in range(1, len(cues) + 1)] and any(numbers)
    print(f"{len(cues)} subtitles, {clock(cues[0][0])} to {clock(max(c[1] for c in cues))}, {len(before)} problems" + (", numbering is wrong" if wrong else ""))
    if a.out:
        scale, add = 1.0, a.shift * 1000
        if a.sync:
            try:
                (x1, y1), (x2, y2) = ([ms(*re.fullmatch(TIME, t.strip()).groups()) for t in s.split("=")] for s in a.sync)
                scale = (y2 - y1) / (x2 - x1)
                add += y1 - x1 * scale
                assert 0.5 < scale < 2
            except (AttributeError, ValueError, ZeroDivisionError, AssertionError):
                sys.exit("error: write two different moments like 00:00:12,000=00:00:14,500")
        cues = [[round(s * scale + add), round(e * scale + add), t] for s, e, t in cues if t]
        gone = sum(c[1] <= 0 for c in cues)
        cues = sorted([max(s, 0), e, t] for s, e, t in cues if e > 0)
        for i, c in enumerate(cues):
            free = cues[i + 1][0] - GAP if i + 1 < len(cues) else c[1] + 3000
            if c[1] > free and free - c[0] >= 300:
                c[1] = free
            need = max(c[0] + SHORT, c[0] + round(visible(c[2]) / a.cps * 1000) + 1)
            if c[1] < need:
                c[1] = max(c[1], min(need, free, c[1] + 3000))
            c[2] = wrap(c[2], a.line)
        vtt = a.out.lower().endswith(".vtt")
        with open(a.out, "w", encoding="utf-8" if vtt else "utf-8-sig", newline="\n") as f:
            f.write("WEBVTT\n\n" if vtt else "")
            f.write("\n".join(f"{i}\n{clock(s, vtt)} --> {clock(e, vtt)}\n{t}\n" for i, (s, e, t) in enumerate(cues, 1)))
        before = problems(cues, a.cps, a.line)
        print(f"written to {a.out}, {len(before)} problems left for a person")
        if gone:
            print(f"note: {gone} subtitles now end before the video starts and were left out")
    for i, at, text in before[:40]:
        print(f"  {i} at {clock(at)}: {text}")
    if len(before) > 40:
        print(f"  ... and {len(before) - 40} more")
    sys.exit(1 if before or (wrong and not a.out) else 0)


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
