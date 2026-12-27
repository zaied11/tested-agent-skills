#!/usr/bin/env python3
"""Look up every quotation, number and date of a text in its sources.

  python trace.py report.docx sources/                     all files of the folder are sources
  python trace.py answer.md paper.pdf table.xlsx page.html
  python trace.py report.md sources/ --out checked.html    also a page with the places marked
"""
import argparse
import difflib
import html
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from figures import MARKS, month
from files import read

QUOTES = [("“", "”"), ("„", "“"), ("„", "”"), ("«", "»"), ("»", "«"), ("‹", "›"), ("「", "」"), ("『", "』"), ("《", "》"), ("\"", "\""), ("＂", "＂")]
SAME = str.maketrans({"’": "'", "‘": "'", "ʼ": "'", "´": "'", "`": "'", "“": '"', "”": '"', "„": '"', "«": '"', "»": '"', "–": "-", "—": "-", "‐": "-", "‑": "-", "−": "-", "\u00a0": " ", "\u202f": " ", "\u2009": " ", "\u00ad": None, "ـ": None,
                      "\u200b": None, "\u200e": None, "\u200f": None, "أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه", "ё": "е"})
HARAKAT = re.compile("[\u064b-\u0652\u0670]")
CJK = "\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af"
WORD = re.compile(rf"[{CJK}]|[^\W_{CJK}](?:[^\W_{CJK}]|[{MARKS}]|['.](?=[^\W\d_{CJK}]))*")
SCALES = [  # words after a number, and what they multiply it by; two values where countries differ
    (r"(?:trillion|trillones|trilhões|трлн|триллион\w*|تريليون\w*|兆|조)", (1e12,)), (r"(?:billion(?:en|s|i)?|bn|bln|b(?!\w))", (1e9, 1e12)), (r"(?:billón|billones|biliões|bilhão|bilhões|bilioni?)", (1e12, 1e9)),
    (r"(?:milliard\w*|miliard\w*|miljard\w*|milyar|miliar|mrd|mld|млрд|мільярд\w*|миллиард\w*|مليار\w*|مليارات|tỷ|tỉ|अरब)\.?", (1e9,)), (r"(?:十億|十亿|십억)", (1e9,)), (r"(?:億|亿|억)", (1e8,)),
    (r"(?:million\w*|millón|millones|milhão|milhões|milioni?|milion\w*|miljoen\w*|miljon\w*|milyon|mill?io|mln|mn|mm(?!\w)|m(?!\w)|млн|мільйон\w*|миллион\w*|مليون\w*|ملايين|triệu|juta|मिलियन|百万|백만)\.?", (1e6,)), (r"(?:千万|千萬|천만|crores?|cr(?!\w)|करोड़)", (1e7,)),
    (r"(?:lakhs?|lacs?|लाख|十万|十萬|십만)", (1e5,)), (r"(?:万|萬|만)", (1e4,)), (r"(?:thousand\w*|tausend|tsd|mille|mila|tysiąc\w*|tys|duizend|tusen\w*|bin(?!\w)|ribu|rb(?!\w)|nghìn|ngàn|тысяч\w*|тыс|тисяч\w*|k(?!\w)|ألف|آلاف|الف|हज़ार|हजार|千|천)\.?", (1e3,)), (r"(?:mil(?!\w))", (1e3, 1e6))]
SCALES = [(re.compile(r"[\s-]?" + p, re.I), v) for p, v in SCALES]
PERCENT = re.compile(r"\s?(?:%|٪|％|per ?cent\b|prozent|por ciento|por cento|pour ?cent|per cento|procent\w*|процент\w*|відсот\w*|yüzde|persen|phần trăm|パーセント|퍼센트|प्रतिशत|(?:في|ب)\s?(?:ال)?م[ئا]ة|بالمئة|بالمائة)", re.I)
NUMBER = re.compile(r"(?<![\w.,/:-])(?<!\w['’])[-−+]?(?:\d{1,3}(?:(?:[ \u00a0\u202f\u2009'’.,٬]\d{3})+|(?:,\d{2})+,\d{3})(?:[.,٫]\d+)?|\d+(?:[.,٫]\d+)?)(?![\d]|[.,:/]\d)")
WORDS = {w: n for n, names in enumerate("zero null cero zéro нуль ноль صفر|one eins ein eine uno una un une um uma один одна одно واحد واحدة bir satu|two zwei dos deux due dois duas два две اثنان اثنين iki dua|three drei tres trois tre três три ثلاثة ثلاث üç tiga|"
         "four vier cuatro quatre quattro quatro четыре أربعة أربع dört empat|five fünf cinco cinq cinque пять خمسة خمس beş lima|six sechs seis sei шесть ستة ست altı enam|seven sieben siete sept sette sete семь سبعة سبع yedi tujuh|eight acht ocho huit otto oito восемь ثمانية ثمان ثماني sekiz delapan|"
         "nine neun nueve neuf nove девять تسعة تسع dokuz sembilan|ten zehn diez dix dieci dez десять عشرة عشر on sepuluh|eleven elf once onze undici одиннадцать|twelve zwölf doce douze dodici doze двенадцать".split("|")) for w in names.split()}
DATE = re.compile(r"(?<![\w/.-])(?:(\d{4})[-/.年]\s?(\d{1,2})[-/.月]\s?(\d{1,2})日?|(\d{1,2})[-/.]\s?(\d{1,2})[-/.]\s?(\d{4})|(\d{1,2})(?:st|nd|rd|th|er|º|ª|\.)?\s+(?:de\s+|of\s+)?([^\W\d_][^\W\d_.]{2,14})\.?,?\s+(?:de\s+)?(\d{4})|([^\W\d_][^\W\d_.]{2,14})\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4}))(?![\w/])")


def digits(text):
    """The digits of all scripts as 0-9, and full-width signs as usual ones; every character keeps its place."""
    return "".join(str(unicodedata.digit(c)) if c.isdigit() and not c.isascii() and unicodedata.digit(c, None) is not None else c for c in text)


def even(text):
    """A text without the differences that do not matter in a quotation."""
    return HARAKAT.sub("", unicodedata.normalize("NFKC", text).translate(SAME)).casefold()


def words(text):
    return WORD.findall(even(text))


def readings(token):
    """The values a written number can have: 1.234 is 1234 in Berlin and 1.234 in Boston."""
    t = re.sub(r"[\s\u00a0\u202f\u2009'’٬+]", "", token.replace("−", "-").replace("٫", "."))
    minus, t = t.startswith("-"), t.lstrip("-")
    points, commas = t.count("."), t.count(",")
    out = set()
    if points and commas:
        last = max(t.rfind("."), t.rfind(","))
        out.add(float(re.sub(r"[.,]", "", t[:last]) + "." + t[last + 1:]) if min(points, commas) == 1 or t[last] not in t[:last] else float(re.sub(r"[.,]", "", t)))
    elif points + commas > 1:
        out.add(float(re.sub(r"[.,]", "", t)))
    elif points + commas:
        whole, part = re.split(r"[.,]", t)
        out.add(float(f"{whole}.{part}"))
        if len(part) == 3 and whole not in ("", "0"):
            out.add(float(whole + part))
    else:
        out.add(float(t))
    return {-x for x in out} | out if minus else out


class Figure:
    """A number in a text: how it is written, what it can mean, where it stands."""

    def __init__(self, text, start, end, values, percent, plain):
        self.text, self.start, self.end, self.values, self.percent, self.plain = text, start, end, values, percent, plain


def figures(text, numbered=True):
    flat, out = digits(text), []
    taken = [m.span() for m in DATE.finditer(flat) if day(m)]
    for m in NUMBER.finditer(flat):
        if any(a <= m.start() < b for a, b in taken):
            continue
        parts = re.split(r"[ \u00a0\u202f\u2009]", m[0]) if re.search(r"\s", m[0]) else []
        values, end = readings(m[0]), m.end()
        for x in parts if len(parts) > 1 and all(len(p) == 3 for p in parts[1:]) else ():
            values |= readings(x)  # "in 12 300 people" may be two numbers
        percent = PERCENT.match(flat, end)
        if percent:
            end = percent.end()
        elif re.search(r"(百分之|yüzde\s|%)$", flat[max(0, m.start() - 6):m.start()], re.I):
            percent = True
        else:
            for p, factors in SCALES:
                s = p.match(flat, end)
                if s and s[0].strip(" -."):
                    values, end = {round(v * f, 6) for v in values for f in factors}, s.end()
                    break
        out.append(Figure(text[m.start():end], m.start(), end, values, bool(percent), m[0]))
    if numbered:
        for m in re.finditer(r"[^\W\d_]+", flat):
            n = WORDS.get(m[0].casefold())
            if n is not None:
                values = {float(n)}
                for p, factors in SCALES:
                    s = p.match(flat, m.end())
                    if s and s[0].strip(" -.") and n:
                        values = {n * f for f in factors}
                        break
                out.append(Figure(m[0], m.start(), m.end(), values, False, ""))
    return out


def day(m):
    """(year, month, day) values that a found date can mean."""
    g = m.groups()
    if g[0]:
        return {(int(g[0]), int(g[1]), int(g[2]))} if 1 <= int(g[1]) <= 12 and 1 <= int(g[2]) <= 31 else set()
    if g[3]:
        a, b, y = int(g[3]), int(g[4]), int(g[5])
        return {(y, mo, d) for mo, d in ((b, a), (a, b)) if 1 <= mo <= 12 and 1 <= d <= 31}
    d, name, y = (g[6], g[7], g[8]) if g[6] else (g[10], g[9], g[11])
    mo = month(f"{d} {name} {y}")
    return {(int(y), mo, int(d))} if mo and 1 <= int(d) <= 31 else set()


class Source:
    def __init__(self, path):
        self.name, self.text = path.name, read(str(path))
        self.flat = even(self.text)
        self.words = [(m[0], m.start(), m.end()) for m in WORD.finditer(self.flat)]
        self.at = defaultdict(list)
        for i, (w, *_) in enumerate(self.words):
            self.at[w].append(i)
        self.figures = figures(self.text)
        flat = digits(self.text)
        self.days = {d: m.start() for m in DATE.finditer(flat) for d in day(m)}

    def near(self, i, size=170):
        """The words around a position, as a set."""
        return set(content(self.text[max(0, i - size):i + size]))

    def show(self, a, b=None, room=60):
        b = b if b is not None else a
        left, right = max(0, a - room), min(len(self.text), b + room)
        cut = " ".join(self.text[left:right].split())
        return ("…" if left else "") + cut + ("…" if right < len(self.text) else "")

    def line(self, i):
        return self.text.count("\n", 0, i) + 1


def content(text):
    """Words that carry the meaning: long ones, and pairs of signs where a language writes without spaces."""
    ws = words(text)
    return [w[:7] for w in ws if len(w) > 3 and not w[0].isdigit()] + [a + b for a, b in zip(ws, ws[1:]) if re.match(rf"[{CJK}]", a) and re.match(rf"[{CJK}]", b)]


def sentences(text):
    start = 0
    for m in re.finditer(r"(?<=[.!?])(?=\s)(?<!\d[.])|(?<=[。！？؟।])|\n", text):
        if text[start:m.start()].strip():
            yield start, m.start()
        start = m.end()
    if text[start:].strip():
        yield start, len(text)


def quotations(text):
    """(start, end, text) of what stands in quotation marks and is long enough to be a quotation."""
    found = []
    for first, last in QUOTES:
        pattern = rf"{re.escape(first)}([^{re.escape(first + last)}\n]{{8,1500}}){re.escape(last)}" if first != last else rf"(?<![\w{re.escape(first)}]){re.escape(first)}(?=\S)([^{re.escape(first)}\n]{{8,1500}})(?<=\S){re.escape(first)}(?!\w)"
        for m in re.finditer(pattern, text):
            if len(words(m[1])) >= (6 if re.search(rf"[{CJK}]", m[1]) else 3) and not any(a < m.end() and m.start() < b for a, b, _ in found):
                found.append((m.start(1), m.end(1), m[1]))
    for m in re.finditer(r"(?m)^\s*>\s?(?!\[!)(.+(?:\n\s*>\s?.+)*)", text):
        inner = re.sub(r"\n\s*>\s?", " ", m[1])
        if len(words(inner)) >= 5 and not any(a < m.end() and m.start() < b for a, b, _ in found):
            found.append((m.start(1), m.end(1), re.sub(r"^\s*[-—–].*$", "", inner)))
    return sorted(found)


def look_up(quote, sources):
    """(state, source, first word, last word, likeness) of the place that fits a quotation best."""
    parts = [words(p) for p in re.split(r"\[\s*(?:…|\.\.\.)\s*\]|…|\.\.\.|\(\s*(?:…|\.\.\.)\s*\)", re.sub(r"\[[^\]…]{1,40}\]", " ￼ ", quote))]
    parts = [p for p in parts if p]
    best = ("missing", None, 0, 0, 0.0)
    if not parts:
        return best
    whole = [w for p in parts for w in p]
    for s in sources:
        have = [w for w, *_ in s.words]
        i, first, ok = 0, None, True
        for p in parts:  # every part has to follow in this order
            hit = next((k for k in s.at.get(p[0], ()) if k >= i and have[k:k + len(p)] == p), None)
            if hit is None:
                ok = False
                break
            first, i = hit if first is None else first, hit + len(p)
        if ok:
            return "found", s, first, i - 1, 1.0
        votes = Counter()
        for j, w in enumerate(whole):
            spots = s.at.get(w, ())
            for k in spots if len(spots) < 400 else ():
                votes[(k - j) // 3] += 1 / (1 + len(spots) ** 0.5)
        for spot, _ in votes.most_common(4):
            a = max(0, spot * 3 - 3)
            piece = have[a:a + len(whole) + 8 + len(whole) // 5]
            m = difflib.SequenceMatcher(None, whole, piece, autojunk=False)
            blocks = [b for b in m.get_matching_blocks() if b.size]
            if not blocks:
                continue
            like = sum(b.size for b in blocks) / len(whole)
            begin, stop = a + max(0, blocks[0].b - blocks[0].a), a + min(len(piece), blocks[-1].b + blocks[-1].size + len(whole) - blocks[-1].a - blocks[-1].size)
            like *= min(1, len(whole) / max(1, stop - begin)) ** 0.3
            if like > best[4]:
                best = ("changed" if like >= 0.6 else "missing", s, begin, max(begin, stop - 1), like)
    return best


def difference(quote, source, a, b):
    """The words that differ, as "report: x, source: y"."""
    mine, theirs = [m for m in WORD.finditer(unicodedata.normalize("NFKC", quote).translate(SAME))], source.words[a:b + 1]
    left, right = [even(m[0]) for m in mine], [w for w, *_ in theirs]
    out = []
    for kind, a1, a2, b1, b2 in difflib.SequenceMatcher(None, left, right, autojunk=False).get_opcodes():
        if kind != "equal":
            out.append(f"\"{' '.join(left[a1:a2]) or '–'}\" ← \"{' '.join(right[b1:b2]) or '–'}\"")
    return out


def equal(a, b):
    return abs(a - b) <= 1e-9 * max(1, abs(a), abs(b))


def rounded(plain, value, real, about=False):
    """Whether value, as it is written, is the rounded form of real."""
    if not real or value * real < 0:
        return False
    v, r = abs(value), abs(real)
    t = re.sub(r"[^\d.,]", "", plain)
    part = re.search(r"[.,](\d{1,2}|\d{4,})$", t)
    shown = re.sub(r"[.,]", "", t).lstrip("0")
    kept = len(shown) if part else max(1, len(shown.rstrip("0")))
    if kept > 4 or kept == 1 and not about and not (v >= 1e6 and v % 1e6 == 0) or equal(v, r):
        return False
    unit = 10.0 ** (len(str(int(v))) - kept) if v >= 1 else 10.0 ** -len(part[1]) if part else 1
    return abs(v - r) <= unit * 0.5000001 and abs(v - r) / r < 0.12


ABOUT = re.compile(r"(~|≈|\b(about|around|nearly|almost|roughly|approx\w*|some|over|under|more than|less than|up to|at least|close to|etwa|rund|circa|ca\.?|fast|gut|über|knapp|environ|près de|presque|plus de|alrededor de|cerca de|casi|unos|unas|más de|aproximadamente|quase|mais de|quasi|oltre|"
                   r"около|почти|примерно|более|yaklaşık|sekitar|hampir|khoảng|gần)|حوالي|نحو|تقريبا|زهاء|قرابة|أكثر من|约|大约|近|超过|約|ほぼ|약|लगभग|करीब)\s*$", re.I)


def trace_number(f, near, sources, before=""):
    """(state, source, position, remark) for a number of the report. before: the words just before it."""
    here, best, close = set(near), None, None
    for s in sources:
        for g in s.figures:
            hit = any(equal(x, y) for x in f.values for y in g.values) or f.percent != g.percent and any(equal(x / 100, y) or equal(x, y / 100) for x in f.values for y in g.values)
            around = None
            if hit or close is None or len(here) > 2:
                around = len(here & s.near(g.start)) / max(1, min(len(here), 12))
            if hit and (best is None or around > best[0]):
                best = (around, s, g)
            elif not hit and around and around >= 0.25 and g.plain:
                if any(rounded(f.plain or f.text, x, y, ABOUT.search(before)) for x in f.values for y in g.values) and (close is None or close[0] != "rounded" or around > close[1]):
                    close = ("rounded", around, s, g)
                elif close is None or close[0] == "other":  # the best hint: same kind of number, same sentence, similar size
                    likely = len(here & s.near(g.start, 70)) / max(1, min(len(here), 12)) + 0.4 * (f.percent == g.percent) + 0.2 * any(x and y and 0.5 < x / y < 2 for x in f.values for y in g.values)
                    if close is None or likely > close[1]:
                        close = ("other", likely, s, g)
    if best and (best[0] >= 0.15 or not here):
        return "found", best[1], best[2].start, ""
    if close and close[0] == "rounded":
        return "rounded", close[2], close[3].start, close[3].text
    if best:
        return "elsewhere", best[1], best[2].start, ""
    spots = sorted(((len(here & s.near(g.start)), i, g.start) for i, s in enumerate(sources) for g in s.figures), reverse=True)[:8]
    for n, i, at in spots if f.percent or len(re.sub(r"\D", "", f.plain).strip("0")) > 2 else ():  # worked out from two numbers that stand together
        if n < 3:
            break
        group = [g for g in sources[i].figures if abs(g.start - at) < 200 and g.plain]
        values = [(x, g) for g in group[:10] for x in g.values if len(g.values) == 1 or x > 100]
        for x, g in values:
            for y, h in values:
                if g is h or not x or not y or x == y or not f.percent and (min(x, y) < 10 or any(1900 < q < 2100 for q in (x, y))):
                    continue
                for sign, z in (("(new − old) / old", (y - x) / abs(x) * 100), ("share", x / y * 100)) if f.percent else (("sum", x + y), ("difference", y - x)):
                    if abs(z) > 1.001 and not (sign == "share" and z > 100) and any(equal(abs(v), abs(round(z, k))) for v in f.values for k in (0, 1, 2)):
                        return "worked out", sources[i], at, f"{g.text} and {h.text}, {sign}"
    if close:
        return "missing", close[2], close[3].start, close[3].text
    return "missing", None, 0, ""


def leave(text):
    """Places in the report whose numbers are no facts: links, code, numbers of lists, headings and notes."""
    out = [m.span() for m in re.finditer(r"```.*?```|`[^`\n]+`|https?://\S+|\]\([^)\s]*\)|\[\^?\d+(?:[,–-]\s?\d+)*\]|(?m:^\s*(?:#+\s*)?\d{1,3}(?:\.\d+)*[.)]?\s+(?=\S))|(?m:^\s*\d{1,3}[.)]\s)|\((?:\d{1,2})\)|(?i:\b(?:figure|fig|table|section|chapter|page|pp?|step|note|abb|tabelle|kapitel|seite|figura|tabla|página|tableau|"
                                               r"рис|табл|стр|الجدول|الشكل|صفحة|図|表|第)\.?\s?\d+(?:\.\d+)*)", text, re.S)]
    return out


def page(text, notes, title):
    """The report as a web page with every place marked."""
    colors = {"found": "#d8f3dc", "rounded": "#d8f3dc", "worked out": "#e0ecff", "elsewhere": "#fff3bf", "changed": "#ffd8a8", "missing": "#ffc9c9"}
    out, at = [], 0
    for start, end, state, remark in sorted(notes, key=lambda x: x[0]):
        if start < at:
            continue
        out += [html.escape(text[at:start]), f'<mark class="{state.replace(" ", "-")}" title="{html.escape(remark, quote=True)}">{html.escape(text[start:end])}</mark>']
        at = end
    out.append(html.escape(text[at:]))
    problems = "".join(f'<li><b dir="auto">{html.escape(text[a:b][:140])}</b><br><span dir="auto">{html.escape(r)}</span></li>' for a, b, s, r in sorted(notes) if s in ("missing", "changed", "elsewhere"))
    style = "".join(f"mark.{k.replace(' ', '-')}{{background:{v}}}" for k, v in colors.items())
    return (f'<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><style>body{{font:17px/1.6 system-ui,sans-serif;max-width:46rem;margin:2rem auto;padding:0 1rem;color:#1b1b1b;background:#fff}}'
            f'mark{{color:#1b1b1b;padding:0 .15em;border-radius:.2em}}{style}p{{white-space:pre-wrap;margin:.6em 0}}li{{margin:.6em 0}}</style></head><body><h1 dir="auto">{html.escape(title)}</h1><p><mark class="found">found</mark> <mark class="worked-out">worked out from the source</mark> '
            f'<mark class="elsewhere">found, but in another context</mark> <mark class="changed">different words</mark> <mark class="missing">not in the sources</mark></p>' + (f"<ol>{problems}</ol><hr>" if problems else "")
            + "".join(f'<p dir="auto">{x}</p>' for x in "".join(out).split("\n") if x.strip()) + "</body></html>")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("report")
    p.add_argument("sources", nargs="+")
    p.add_argument("--out", help="write a page with the marked text")
    p.add_argument("--all", action="store_true", help="also list what was found, with its place in the source")
    a = p.parse_args()
    paths = []
    for x in map(Path, a.sources):
        if not x.exists():
            sys.exit(f"error: {x} does not exist")
        paths += sorted(f for f in x.rglob("*") if f.is_file() and not f.name.startswith(".") and f.resolve() != Path(a.report).resolve()) if x.is_dir() else [x]
    sources = []
    for f in paths:
        try:
            sources.append(Source(f))
        except SystemExit as e:
            print(f"left out: {f.name} ({str(e).replace('error: ', '')})")
    sources = [s for s in sources if s.words]
    if not sources:
        sys.exit("error: no source could be read")
    text = read(a.report)
    notes, count = [], Counter()
    quotes = quotations(text)
    for start, end, quote in quotes:
        state, s, first, last, like = look_up(quote, sources)
        if state == "found":
            remark = f"{s.name}, line {s.line(s.words[first][1])}"
        elif state == "changed":
            remark = f"{s.name}, line {s.line(s.words[first][1])}: " + "; ".join(difference(quote, s, first, last)[:6])
        else:
            remark = "no source has these words" + (f"; nearest, in {s.name}: {s.show(s.words[first][1], s.words[last][2], 20)}" if s and like > 0.35 else "")
        notes.append((start, end, state, remark))
        count["quotations"] += 1
    skip = leave(text)
    flat = digits(text)
    spans = list(sentences(text))
    about = lambda i: next((content(text[x:y]) for x, y in spans if x <= i < y), [])
    for m in DATE.finditer(flat):
        want = day(m)
        if not want or any(x <= m.start() < y for x, y in skip) or any(x <= m.start() < y for x, y, _ in quotes):
            continue
        count["dates"] += 1
        hit = next(((s, d) for s in sources for d in want if d in s.days), None)
        if hit:
            notes.append((m.start(), m.end(), "found", f"{hit[0].name}, line {hit[0].line(hit[0].days[hit[1]])}"))
        else:
            near = sorted((abs((y - w[0]) * 372 + (mo - w[1]) * 31 + d - w[2]), s.name, f"{y}-{mo:02}-{d:02}") for s in sources for y, mo, d in s.days for w in want)[:1]
            notes.append((m.start(), m.end(), "missing", "no source has this date" + (f"; {near[0][1]} has {near[0][2]}" if near and near[0][0] < 800 else "")))
    small = 0
    for f in figures(text, numbered=False):
        if any(x <= f.start < y for x, y in skip) or any(x <= f.start < y for x, y, _ in quotes):
            continue
        near = about(f.start)
        state, s, at, remark = trace_number(f, near, sources, text[max(0, f.start - 20):f.start])
        year = len(f.plain) == 4 and any(1500 < v < 2200 for v in f.values)
        if state in ("missing", "elsewhere") and not f.percent and not year and max(f.values) <= 12 and all(v == int(v) for v in f.values):
            small += 1  # "3 reasons" counts parts of the report itself
            continue
        count["numbers"] += 1
        where = f"{s.name}, line {s.line(at)}" if s else ""
        shown = {"found": where, "rounded": f"{where}: {remark}", "worked out": f"{where}: from {remark}", "elsewhere": f"stands in {where}, but in another context: {s.show(at, room=50) if s else ''}",
                 "missing": "no source has this number" + (f"; {where} has {remark}: {s.show(at, room=45)}" if s else "")}[state]
        notes.append((f.start, f.end, state, shown))
    order = {"missing": "NOT FOUND", "changed": "CHANGED", "elsewhere": "LOOK", "worked out": "WORKED OUT", "rounded": "ROUNDED", "found": "found"}
    tally = Counter(n[2] for n in notes)
    for state in order:
        for start, end, kind, remark in sorted(notes):
            if kind == state and (state in ("missing", "changed", "elsewhere", "worked out") or a.all):
                said = " ".join(text[start:end].split())
                print(f"{order[state]:10} line {text.count(chr(10), 0, start) + 1}: {said[:90]}{'…' if len(said) > 90 else ''}\n           {remark}")
    good = tally["found"] + tally["rounded"]
    print(f"\n{count['quotations']} quotations, {count['numbers']} numbers and {count['dates']} dates looked up in {len(sources)} source{'s' * (len(sources) != 1)}: {good} found" + (f" ({tally['rounded']} rounded)" if tally["rounded"] else "")
          + f", {tally['worked out']} worked out, {tally['elsewhere']} in another context, {tally['changed']} changed, {tally['missing']} not found" + (f". {small} small numbers left out" if small else ""))
    if a.out:
        if Path(a.out).resolve() == Path(a.report).resolve():
            sys.exit("error: --out must be another file")
        Path(a.out).write_text(page(text, notes, Path(a.report).name), encoding="utf-8")
        print(f"written to {a.out}")
    sys.exit(1 if tally["missing"] + tally["changed"] + tally["elsewhere"] else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
