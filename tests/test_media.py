import re
import shutil
import struct
import subprocess
import zlib

import pytest
from test_everyday import load

SRT = """1
00:00:01,000 --> 00:00:03,000
Hello there

2
00:00:02,500 --> 00:00:03,000
This line is far too long to read in half a second, honestly, it is

4
00:00:06,000 --> 00:00:06,300
مَرْحَبًا

5
00:00:08,000 --> 00:00:10,000

6
00:00:10,000 --> 00:00:12,000
2027
is a year
"""


def test_subtitles(run):
    s = "subtitle-fixer/fix_srt.py"
    _, out = run(s, "a.srt", ok=1, files={"a.srt": SRT})
    assert out.startswith("5 subtitles") and "numbering is wrong" in out and "overlaps the next one by 0.50 s" in out and "is empty" in out and "a line has 67 characters" in out
    _, out = run(s, "a.srt", "-o", "b.srt", "--shift", -1, ok=0)
    text = (run.dir / "b.srt").read_text(encoding="utf-8-sig")
    assert text.startswith("1\n00:00:00,000 --> 00:00:01,460\nHello there\n\n2\n00:00:01,500 --> 00:00:04,") and "\n4\n00:00:09,000 --> 00:00:11,000\n2027\nis a year\n" in text
    assert "0 problems left" in out and "This line is far too long to read\nin half a second, honestly, it is\n" in text
    run(s, "a.srt", "-o", "c.vtt", "--sync", "00:00:01,000=00:00:02,000", "00:00:11,000=00:00:17,000", ok=0)
    vtt = (run.dir / "c.vtt").read_text(encoding="utf-8")
    assert vtt.startswith("WEBVTT\n\n1\n00:00:02.000 -->") and "00:00:15.500 --> 00:00:18.500" in vtt


def test_chapters(run):
    s = "youtube-chapters/chapters.py"
    _, out = run(s, "check", "c.txt", "--length", "5:00", ok=0, files={"c.txt": "Watch:\n0:00 Intro\n(1:05) - First step\n3:10 | The result\nThanks!\n"})
    assert out.endswith("0:00 Intro\n1:05 First step\n3:10 The result\n")
    _, out = run(s, "check", "d.txt", ok=1, files={"d.txt": "0:05 Intro\n0:09 Next\n"})
    assert "only 2 chapters" in out and "must be 0:00" in out and "only 4 seconds long" in out
    _, out = run(s, "outline", "a.srt", "--every", 5, ok=0, files={"a.srt": SRT})
    assert out.startswith("0:01  Hello there") and "2027 is a year" in out


def test_video_plan(run):
    s = "video-size-planner/video_size.py"
    _, out = run(s, "--length", "12:30", "--target", "25MB", ok=0)
    assert "picture 133 kbit/s" in out and "-pass 1" in out and "-pass 2" in out and "poor" in out
    assert "cannot work" in run(s, "--length", "2:00:00", "--target", "25MB", ok=1)[1]


@pytest.mark.skipif(not (shutil.which("ffmpeg") and shutil.which("ffprobe")), reason="needs ffmpeg")
def test_video_really_fits(run):
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=640x360:r=25:d=8", "-f", "lavfi", "-i", "sine=d=8", "-shortest", "-c:v", "libx264", "-c:a", "aac", "in.mp4"], cwd=run.dir, check=True)
    _, out = run("video-size-planner/video_size.py", "--input", "in.mp4", "--target", "300KB", "--vertical", "--audio", 48, "--run", "-o", "o.mp4", ok=0)
    assert (run.dir / "o.mp4").stat().st_size <= 300_000 and "under the limit" in out
    w, h = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", "o.mp4"], cwd=run.dir, capture_output=True, text=True).stdout.strip().split(",")[:2]
    assert abs(int(w) / int(h) - 9 / 16) < 0.02


def png(w, h):
    chunk = lambda k, d: struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(b"")) + chunk(b"IEND", b"")


def test_print_size(run):
    s = "print-size-check/print_size.py"
    _, out = run(s, "p.png", "--size", "a4", ok=0, files={"p.png": png(3508, 2480)})
    assert "300 pixels per inch, sharp" in out and "29.7 x 21 cm" in out and "cropped" not in out
    _, out = run(s, "p.png", "--size", "10x15cm", "--bleed", "3mm", ok=0)
    assert "6% of the picture is cropped, at the top and bottom" in out or "cropped" in out
    _, out = run(s, "q.png", "--size", "a3", ok=1, files={"q.png": png(1200, 800)})
    assert "too small" in out and "4961 x 3508" in out


def test_contrast(run):
    s = "color-contrast-fixer/contrast.py"
    m = load("color-contrast-fixer/scripts/contrast.py")
    assert round(m.ratio((0, 0, 0), (255, 255, 255)), 6) == 21 and round(m.ratio(m.parse("#777"), m.parse("white")), 2) == 4.48
    _, out = run(s, "#777", "#fff", ok=1)
    fixed = re.search(r"change the text to (#\w+)", out)[1]
    assert out.startswith("FAIL  4.47") and m.ratio(m.parse(fixed), (255, 255, 255)) >= 4.5 and fixed in ("#767676", "#757575")
    _, out = run(s, "p.csv", ok=1, files={"p.csv": "name,text,background,kind\nButton,#ffffff,#f59e0b,\nTitle,#777777,#ffffff,large\n"})
    assert "2 pairs, 1 fail" in out
    r = __import__("random").Random(3)
    for _ in range(60):
        a, b = (tuple(r.randrange(256) for _ in range(3)) for _ in range(2))
        c = m.repair(a, b, 4.5)
        assert c is None and max(m.ratio((0, 0, 0), b), m.ratio((255, 255, 255), b)) < 4.5 or m.ratio(c, b) >= 4.5


def test_seo(run):
    good = """<!doctype html><html lang="ar" dir="rtl"><head><title>متجر النور للنظارات في كركوك</title><meta name="viewport" content="w">
<meta name="description" content="نظارات طبية وشمسية بمقاسات مضبوطة، مع فحص نظر مجاني وتوصيل خلال يومين إلى كل المحافظات."><link rel="canonical" href="https://x.example/">
<meta property="og:title" content="a"><meta property="og:description" content="b"><meta property="og:image" content="https://x.example/a.png">
<script type="application/ld+json">{"a":1}</script></head><body><h1>نظارات</h1><h2>أسعار</h2><img src="a.png" alt=""><a href="/x"><img src="b.png" alt="الرئيسية"></a>""" + "<p>كلمة نص </p>" * 60 + "</body></html>"
    assert run("page-seo-check/seo_check.py", "g.html", ok=0, files={"g.html": good})[1].endswith("Nothing missing.\n")
    bad = '<html lang="ar"><title>Hi</title><title>x</title><meta name=robots content="noindex"><h1>A</h1><h1>B</h1><h3>C</h3><img src=q.png><a href="/z"></a><a href="/y">click here</a><script type="application/ld+json">{a}</script><script>var x="words words"</script>'
    _, out = run("page-seo-check/seo_check.py", "b.html", ok=1, files={"b.html": bad})
    for x in ("noindex", "2 main headings", "1 of 1 images", 'no dir="rtl"', "no viewport", "not valid JSON", "1 links have no text", "say nothing", "2 title tags", "meta description", "jump from h1 to h3"):
        assert x in out, (x, out)
