#!/usr/bin/env python3
"""Check and repair subtitles (.srt, .vtt, .ass, .sbv), and keep their times through a translation.

  python fix_srt.py film.srt                         only look
  python fix_srt.py film.srt -o fixed.srt            repair (or -o fixed.vtt)
  python fix_srt.py film.srt -o fixed.srt --shift -1.5
  python fix_srt.py film.srt -o fixed.srt --sync 00:00:12,000=00:00:14,500 01:20:05,000=01:23:20,000
  python fix_srt.py film.srt --texts texts.txt                       the words without the times, one numbered line each, to translate
  python fix_srt.py film.srt --translated texts.es.txt -o film.es.srt     the translation with the times of the film
"""
import argparse
import re
import sys
import unicodedata
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from files import decode, load, read as text_in

TIME = r"(?:(\d+):)?(\d{1,2}):(\d{1,2})[,.](\d{1,3})"
ARROW = re.compile(rf"^\s*{TIME}\s*-->\s*{TIME}")
SBV = re.compile(rf"^\s*{TIME},{TIME}\s*$")
ASS = re.compile(rf"^Dialogue:[^,]*,\s*{TIME},\s*{TIME},(?:[^,]*,){{6}}(.*)$")
GAP, SHORT, LONG = 40, 800, 7500
# (letters, characters a second, characters in a line) for scripts that need other limits than 20 and 42
PACE = [("[\u3040-\u30ff]", 7, 16), ("[\u3400-\u9fff]", 9, 16), ("[\uac00-\ud7af]", 12, 16), ("[\u0e00-\u0e7f]", 17, 35), ("[\u0900-\u097f]", 22, 42)]


def ms(h, m, s, f):
    return ((int(h or 0) * 60 + int(m)) * 60 + int(s)) * 1000 + int(f.ljust(3, "0"))


def clock(t, vtt=False):
    t = max(int(t), 0)
    return f"{t // 3600000:02}:{t // 60000 % 60:02}:{t // 1000 % 60:02}{'.' if vtt else ','}{t % 1000:03}"


def read(path, encoding=None):
    """([[start, end, text]], [the number above each subtitle])"""
    kind, raw, _ = load(path)
    if kind != "text":
        sys.exit("error: this is no subtitle file. Give a .srt, .vtt, .ass or .sbv file")
    text, name, others = decode(raw, encoding)
    if others:
        print(f"note: this is not UTF-8. It was read as {name}: {others[0][1][:60]}\n      If that is no language, use --encoding with one of: {', '.join(e for e, _ in others[1:])}")
    lines, cues, numbers = text.replace("\r\n", "\n").replace("\r", "\n").split("\n"), [], []
    spoken = [m for m in map(ASS.match, lines) if m]
    if spoken:  # .ass and .ssa: \\N is a new line, and {...} holds instructions
        cues = sorted([ms(*m.groups()[:4]), ms(*m.groups()[4:8]), re.sub(r"\{[^}]*\}", "", m[9]).replace("\\N", "\n").replace("\\n", "\n").replace("\\h", " ").strip()] for m in spoken)
        return cues, []
    arrow = SBV if not any(map(ARROW.match, lines)) else ARROW
    at = [i for i, x in enumerate(lines) if arrow.match(x)]
    for i, j in zip(at, [*at[1:], None]):
        g = arrow.match(lines[i]).groups()
        body = lines[i + 1:j]
        if j is not None and body and re.fullmatch(r"\s*\d+\s*", body[-1]) and (len(body) == 1 or not body[-2].strip() or lines[i - 1].strip().isdigit()):
            body.pop()
        numbers.append(lines[i - 1].strip() if i else "")
        cues.append([ms(*g[:4]), ms(*g[4:]), "\n".join(x.strip() for x in body if x.strip())])
    return cues, numbers if arrow is ARROW else []


def without_sounds(text):
    """The text without notes for people who do not hear, such as [door closes], (laughs), ♪ songs ♪ and ANNA:"""
    text = re.sub(r"\[[^\]]*\]|\([^)]*\)|（[^）]*）|【[^】]*】", "", text)
    lines = [re.sub(r"^((?:<[^>]+>)*\s*[-–]?\s*)([^:\n<]{2,30}):\s+", lambda m: m[1] if m[2].isupper() else m[0], x) for x in text.split("\n") if not re.match(r"\W*[♪♫]", x)]
    text = "\n".join(re.sub(r" {2,}", " ", x).strip() for x in lines)
    for _ in range(3):
        text = re.sub(r"<(\w+)[^>]*>\s*</\1>", "", text)
    return "\n".join(x.strip() for x in text.split("\n") if re.search(r"\w", re.sub("<[^>]*>", "", x)))


def translated(cues, path):
    """Puts the lines "12| text" of a translation into the subtitles with these numbers. Nothing may be missing."""
    found = {}
    for line in text_in(path).splitlines():
        if m := re.match(r"\s*\W?(\d+)\W?\s*[|｜]\s?(.*)", line):
            if int(m[1]) in found:
                sys.exit(f"error: the number {int(m[1])} is there twice")
            found[int(m[1])] = "\n".join(x.strip() for x in m[2].split(" / ")).strip()
    here, wanted = set(found), {i for i, c in enumerate(cues, 1) if c[2]}
    empty = [i for i in sorted(here & wanted) if not found[i]]
    for what, numbers in (("missing from the translation", sorted(wanted - here)), ("without a text", empty), ("not in the film", sorted(here - wanted))):
        if numbers:
            sys.exit(f"error: {len(numbers)} lines are {what}: {', '.join(map(str, numbers[:30]))}{' ...' * (len(numbers) > 30)}. Translate them, then run this again")
    return [[s, e, found.get(i, "")] for i, (s, e, _) in enumerate(cues, 1)]


def visible(text):
    text = re.sub(r"<[^>]+>|\{[^}]*\}", "", text)
    return sum(1 for c in text.replace("\n", " ") if unicodedata.category(c) not in ("Mn", "Cf"))


def wrap(text, limit):
    """Two balanced lines when a line is too long and dialogue dashes do not fix the layout."""
    lines = text.split("\n")
    if re.search("[\u3040-\u30ff\u3400-\u9fff]", text) and len(lines) == 1 and visible(text) > limit and "<" not in text:
        # no spaces between words, so a line may only be cut after a sign or a space; other places need a person
        cuts = [(max(visible(text[:m.end()]), visible(text[m.end():])), m.end()) for m in re.finditer(r"[、。，．！？!?…；：」』）\s]+", text) if m.end() < len(text)]
        best = min(cuts, default=(limit + 1, 0))
        return f"{text[:best[1]].rstrip()}\n{text[best[1]:].lstrip()}" if best[0] <= limit else text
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
    p.add_argument("--cps", type=float, help="characters a second a viewer can read; the default depends on the writing, 20 for most")
    p.add_argument("--line", type=int, help="characters in a line; the default depends on the writing, 42 for most")
    p.add_argument("--encoding", help="only when letters come out wrong, such as cp1251")
    p.add_argument("--texts", metavar="FILE", help="write the words without the times, one numbered line for each subtitle")
    p.add_argument("--translated", metavar="FILE", help="put these lines, translated, in place of the words")
    p.add_argument("--drop-sounds", action="store_true", help="leave out notes such as [door closes], (laughs), ♪ and the names of speakers in capitals")
    a = p.parse_args()
    cues, numbers = read(a.file, a.encoding)
    if not cues:
        sys.exit("error: no subtitles found in this file")
    if a.translated:
        if not a.out:
            sys.exit("error: name the new file with -o")
        cues = translated(cues, a.translated)
    if a.drop_sounds:
        cues = [[s, e, without_sounds(t)] for s, e, t in cues]
    if a.texts:
        with open(a.texts, "w", encoding="utf-8") as f:
            f.writelines(f"{i}| {t.replace(chr(10), ' / ')}\n" for i, (_, _, t) in enumerate(cues, 1) if t)
        print(f"{sum(bool(c[2]) for c in cues)} lines written to {a.texts}. Keep the number and the sign | in every line; / marks a new line")
        return
    words = re.findall(r"[^\W\d_]", "".join(c[2] for c in cues))
    pace = next((p[1:] for p in PACE if len(re.findall(p[0], "".join(words))) > 0.2 * len(words)), (20, 42))
    a.cps, a.line = a.cps or pace[0], a.line or pace[1]
    before = problems(cues, a.cps, a.line)
    wrong = numbers != [str(i) for i in range(1, len(cues) + 1)] and any(numbers) and not a.translated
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
    main()
