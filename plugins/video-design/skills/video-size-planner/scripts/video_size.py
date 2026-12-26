#!/usr/bin/env python3
"""Make a video fit a size limit.

  python video_size.py --length 12:30 --target 25MB                          only plan
  python video_size.py --input talk.mp4 --target 25MB --run -o small.mp4     convert until it fits
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.stdout.reconfigure(encoding="utf-8")
HEIGHTS = [2160, 1440, 1080, 720, 540, 480, 360, 240]


def size(text):
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*(KB|MB|GB|MIB|GIB)", text.strip().upper().replace(",", ".").replace("MO", "MB").replace("GO", "GB"))
    if not m:
        raise argparse.ArgumentTypeError("write the size like 25MB")
    return float(m[1]) * {"KB": 1e3, "MB": 1e6, "GB": 1e9, "MIB": 1 << 20, "GIB": 1 << 30}[m[2]]


def seconds(text):
    parts = text.split(":")
    if not all(re.fullmatch(r"\d+(\.\d+)?", x) for x in parts) or len(parts) > 3:
        raise argparse.ArgumentTypeError("write the length like 12:30 or 1:05:00")
    return sum(float(x) * 60 ** i for i, x in enumerate(reversed(parts)))


def probe(path):
    if not shutil.which("ffprobe"):
        sys.exit("error: ffprobe (part of ffmpeg) is not installed; use --length instead of --input to plan only")
    r = subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path], capture_output=True, text=True)
    info = json.loads(r.stdout or "{}")
    video = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), None)
    if not video or "duration" not in info.get("format", {}):
        sys.exit(f"error: {path} is not a readable video")
    turn = any(abs(int(float(d.get("rotation", 0)))) in (90, 270) for d in video.get("side_data_list", []))
    w, h = (video["height"], video["width"]) if turn else (video["width"], video["height"])
    top, _, low = video.get("avg_frame_rate", "30/1").partition("/")
    fps = float(top) / float(low or 1) if float(low or 1) else 30
    return float(info["format"]["duration"]), w, h, fps or 30, any(s.get("codec_type") == "audio" for s in info["streams"])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--length", type=seconds)
    g.add_argument("--input")
    p.add_argument("--target", type=size, required=True, help="such as 25MB")
    p.add_argument("--audio", type=int, default=128, help="audio in kbit/s; 64 is enough for speech")
    p.add_argument("--fps", type=float, help="lower the frame rate to this")
    p.add_argument("--vertical", action="store_true", help="cut out the middle in 9:16")
    p.add_argument("--run", action="store_true")
    p.add_argument("-o", "--out", default="small.mp4")
    a = p.parse_args()
    length, w, h, fps, sound = probe(a.input) if a.input else (a.length, 1920, 1080, 30, True)
    if not length:
        sys.exit("error: the length is zero")
    if a.vertical:
        w = min(w, round(h * 9 / 16))
    fps = min(fps, a.fps or fps)
    audio = a.audio if sound else 0
    video = int(a.target * 8 * 0.98 / length / 1000 - audio)
    if video < 50:
        sys.exit(f"This cannot work: only {max(video, 0)} kbit/s would be left for the picture. Shorten the video to "
                 f"{int(a.target * 8 * 0.98 / (audio + 150) / 1000 // 60)} minutes or less, or raise the limit.")
    short = min(w, h)
    fits = [x for x in HEIGHTS if x <= short and video * 1000 / (x * x * max(w, h) / short * fps) >= 0.045]
    goal = fits[0] if fits else min(HEIGHTS[-1], short)
    quality = video * 1000 / (goal * goal * max(w, h) / short * fps)
    print(f"length {int(length // 60)}:{int(length % 60):02}, picture {video} kbit/s, sound {audio} kbit/s")
    print(f"resolution {goal}p" + (f" (from {short}p)" if a.input and goal < short else "") + f", {fps:g} frames a second")
    print("quality: " + ("good" if quality >= 0.08 else "fine for talks and screens, soft in fast scenes" if quality >= 0.045 else "poor: shorten or split the video if you can"))
    chain = (["crop=ih*9/16:ih"] if a.vertical and w < h else []) + [f"scale={'-2:' + str(goal) if w >= h else str(goal) + ':-2'}"]
    source = a.input or "input.mp4"
    common = lambda k: ["ffmpeg", "-y", "-v", "error", "-i", source, "-map", "0:v:0", "-map", "0:a:0?", "-vf", ",".join(chain), *(["-r", f"{a.fps:g}"] if a.fps else []),
                        "-c:v", "libx264", "-preset", "slow", "-pix_fmt", "yuv420p", "-b:v", f"{k}k"]
    first = lambda k: [*common(k), "-pass", "1", "-an", "-f", "null", os.devnull]
    second = lambda k: [*common(k), "-pass", "2", *(["-c:a", "aac", "-b:a", f"{audio}k"] if audio else ["-an"]), "-movflags", "+faststart", a.out]
    quote = lambda c: " ".join(f'"{x}"' if re.search(r"[\s*?]", x) else x for x in c)
    if not a.run:
        print("\n" + quote(first(video)) + "\n" + quote(second(video)))
        return
    if not a.input or not shutil.which("ffmpeg"):
        sys.exit("error: --run needs --input and an installed ffmpeg")
    if os.path.abspath(a.out) == os.path.abspath(a.input):
        sys.exit("error: choose another name for the new file")
    with tempfile.TemporaryDirectory() as tmp:
        for turn in range(4):
            for cmd in (first(video), second(video)):
                r = subprocess.run([*cmd[:-1], "-passlogfile", os.path.join(tmp, "log"), cmd[-1]], capture_output=True, text=True)
                if r.returncode:
                    sys.exit(f"error: ffmpeg failed: {r.stderr.strip()[-300:]}")
            got = os.path.getsize(a.out)
            if got <= a.target:
                print(f"\n{a.out}: {got / 1e6:.2f} MB, under the limit of {a.target / 1e6:.2f} MB")
                return
            print(f"try {turn + 1}: {got / 1e6:.2f} MB is too large, once more")
            video = max(int((video + audio) * a.target / got * 0.96 - audio), 30)
    sys.exit("The file is still too large. Shorten the video or raise the limit.")


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
