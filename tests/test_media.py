import re
import shutil
import struct
import subprocess
import zlib

import pytest
from conftest import ROOT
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


def test_contrast_of_a_style_sheet(run):
    css = """/* theme */ :root{--ink:#1c2430;--soft:#9aa5b5;--paper:#f6f7f9;--main:hsl(217 72% 43%);--x:var(--soft)}
@media (prefers-color-scheme: dark){:root{--ink:#e8ebf0;--soft:#6a7480;--paper:#14181e;--main:#8db8ff}}
body{background:var(--paper);color:var(--ink)} .note{color:var(--x)} .big{color:#888;font-size:2rem}
.btn{background:var(--main);color:white} .btn:hover{color:#ddd} .hero{background:linear-gradient(red,blue);color:#fff}
.card{background:#fff; .title{color:#ccc} }"""
    _, out = run("color-contrast-fixer/contrast.py", "s.css", ok=1, files={"s.css": css, "p.html": f"<html><style>{css}</style></html>"})
    fails = re.findall(r"^FAIL  ([\d.]+) \(needs [\d.]+\)  (.*?): #", out, re.M)
    assert ("2.32", ".note (on the background of the page)") in fails and ("1.60", ".card .title") in fails and any(n == "dark: .btn" for _, n in fails) and not any(n in (".btn", ".big") for _, n in fails), fails
    assert "1 rules put text on a picture" in out or "2 rules put text on a picture" in out
    assert run("color-contrast-fixer/contrast.py", "p.html", ok=1)[1] == out
    parse = load("color-contrast-fixer/scripts/contrast.py").parse
    for text in ("red", "#f00", "#ff0000ff", "0xFFFF0000", "rgb(255 0 0)", "rgb(100%,0%,0%)", "hsl(0,100%,50%)", "0 100% 50%", "oklch(0.628 0.2577 29.23)"):
        assert parse(text) == (255, 0, 0), text
    assert parse("rgb(0 0 0 / 50%)") == (128, 128, 128) and parse("#00000080", (0, 0, 0)) == (0, 0, 0)


def test_translated_subtitles_keep_their_times(run):
    s = "subtitle-fixer/fix_srt.py"
    srt = "1\n00:00:01,000 --> 00:00:03,000\n<i>[door closes]</i>\nANNA: Hello there,\nmy friend.\n\n2\n00:00:04,000 --> 00:00:06,000\n♪ music ♪\n\n3\n00:00:07,000 --> 00:00:09,000\nNote: they (still) walk.\n"
    run(s, "f.srt", "--texts", "t.txt", "--drop-sounds", ok=0, files={"f.srt": srt})
    assert (run.dir / "t.txt").read_text(encoding="utf-8") == "1| Hello there, / my friend.\n3| Note: they walk.\n"
    assert "1 lines are missing from the translation: 3" in run(s, "f.srt", "--drop-sounds", "--translated", "es.txt", "-o", "es.srt", ok=1, files={"es.txt": "1| Hola, / amigo.\n"})[1]
    run(s, "f.srt", "--drop-sounds", "--translated", "es.txt", "-o", "es.srt", ok=0, files={"es.txt": "1 | Hola, / amigo.\n\n3| Siguen.\n"})
    assert (run.dir / "es.srt").read_text(encoding="utf-8-sig") == "1\n00:00:01,000 --> 00:00:03,000\nHola,\namigo.\n\n2\n00:00:07,000 --> 00:00:09,000\nSiguen.\n"


def test_other_subtitle_files(run):
    ass = "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\nDialogue: 0,0:00:05.10,0:00:07.00,Default,,0,0,0,,{\\i1}Second, line\\Nhere{\\i0}\nDialogue: 0,0:00:01.00,0:00:03.00,Default,,0,0,0,,First\n"
    files = {"a.ass": ass, "b.sbv": "0:00:01.000,0:00:03.000\nFirst\n\n0:00:05.100,0:00:07.000\nSecond, line\nhere\n"}
    want = "1\n00:00:01,000 --> 00:00:03,000\nFirst\n\n2\n00:00:05,100 --> 00:00:07,000\nSecond, line\nhere\n"
    for name in files:
        run("subtitle-fixer/fix_srt.py", name, "-o", "o.srt", ok=0, files=files)
        assert (run.dir / "o.srt").read_text(encoding="utf-8-sig") == want
    out = run("youtube-chapters/chapters.py", "outline", "t.txt", "--every", 30, ok=0, files={"t.txt": "0:00\nhello everyone\n0:15\n15 seconds\ntoday we cook\n1:05 then we eat\n"})[1]
    assert "0:00  hello everyone" in out and "today we cook" in out and "1:05  then we eat" in out


FAULTS = ["user-scalable", "loaded with @import", "stand too close", "100dvh", "purple gradient", "filled with a gradient", "too alike", "smaller than 12px", "focus ring is switched off", "colored stripe", "transition: all", "animates size or position",
          "smaller than 16px", "words that fit every product", "a claim about numbers", "clickable, but no button", "without alt", "without width and height", "animated GIF", "field without a label", "only an icon and no name", "leads nowhere", "John Doe",
          "embedded page without a title", "without header cells", "starts by itself with sound", "tabindex above 0", "a heading level is left out", "more than one main heading", "pasting is blocked", "without lang", "prefers-reduced-motion", "only fonts that everybody uses",
          "hardly be told apart"]


def test_design_check_finds_every_fault(run):
    page = (ROOT / "tests" / "pages" / "faults.html").read_text(encoding="utf-8")
    code, out = run("page-design-check/design_check.py", "faults.html", files={"faults.html": page}, ok=1)
    assert not [f for f in FAULTS if f not in out], out


def test_design_check_leaves_good_work_alone(run):
    page = """<!doctype html><html lang="ar" dir="rtl"><head><meta name="viewport" content="width=device-width, initial-scale=1"><title>خبز</title><style>
:root{--ink:#22180f;--paper:#fff}@font-face{font-family:Markazi;src:url(m.woff2);font-display:swap}
body{font-family:Markazi,serif;line-height:1.7;color:var(--ink);background:var(--paper)}
a:focus-visible,button:focus-visible{outline:3px solid #8a4b12}input{font-size:1rem}.menu{transition:transform .2s;margin-inline-start:1rem}.top{min-height:100dvh}
@media (prefers-reduced-motion: reduce){.menu{transition:none}}</style></head><body><main><h1>خبز اليوم</h1><h2>من الفرن الساعة ٦</h2>
<img src="bread.jpg" alt="رغيف على خشب" width="800" height="600"><label for="n">الاسم</label><input id="n" name="n" autocomplete="name"><label>الهاتف <input type="tel"></label>
<button type="button" aria-label="إغلاق"><svg aria-hidden="true"></svg></button><a href="/order">اطلب</a><table><tr><th>النوع</th></tr><tr><td>صمون</td></tr></table></main></body></html>"""
    code, out = run("page-design-check/design_check.py", "good.html", files={"good.html": page}, ok=0)
    assert "0 places shut people out, 0 are slow or jumpy, 0 signs" in out, out


def test_design_check_reads_components(run):
    jsx = """import { Trash2 } from "lucide-react";
type Props<T> = { items: Array<T>; size: number };
export function List({ items, onOpen, ...rest }: Props<string>) {
  const small = items.length < 3 && rest.size > 2;
  return (
    <>
      {items.map((i) => (
        <div key={i} className="rounded-xl p-4" onClick={() => onOpen(i > 2 ? "a" : `b${i}`)}>{i}</div>
      ))}
      <button className="outline-none transition-all"><Trash2 /></button>
      <button onClick={save} className="focus-visible:ring-2 outline-none">Save</button>
      <Button aria-label="Close"><X /></Button>
      <input {...rest} />
      <label>Name <input name="n" /></label>
      <img src={i.url} alt="" className="h-8 w-8" />
    </>
  );
}
"""
    vue = '<template>\n  <span @click="open">x</span>\n  <img :src="a" :alt="b" :width="1" :height="2">\n  <a :href="to">Go</a>\n  <textarea v-model="t"></textarea>\n</template>\n<style scoped>\n.a { &:hover { color: #999; background: #fff } }\n</style>\n'
    code, out = run("page-design-check/design_check.py", "src", "--all", files={"src/list.tsx": jsx, "src/view.vue": vue, "src/util.ts": "export const a = <T,>(x: T) => x;\nif (a < b || c > d) {}\n"}, ok=1)
    for part in ("list.tsx:8  <div onClick>", "list.tsx:10  outline-none", "list.tsx:10  Trash2", "list.tsx:10  transition-all", "view.vue:2  <span @click>", "view.vue:5", "view.vue:8  .a :hover"[:12]):
        assert part in out, part + "\n" + out
    assert not any(f"list.tsx:{n} " in out + " " or f"list.tsx:{n}\n" in out for n in (4, 11, 12, 13, 14, 15)) and "view.vue:3" not in out and "view.vue:4" not in out and "util.ts" not in out, out
