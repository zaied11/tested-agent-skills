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
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")
TIME = r"(?:(\d+):)?(\d{1,2}):(\d{1,2})[,.](\d{1,3})"
ARROW = re.compile(rf"^\s*{TIME}\s*-->\s*{TIME}")
GAP, SHORT, LONG = 40, 800, 7500
# (letters, characters a second, characters in a line) for scripts that need other limits than 20 and 42
PACE = [("[\u3040-\u30ff]", 7, 16), ("[\u3400-\u9fff]", 9, 16), ("[\uac00-\ud7af]", 12, 16), ("[\u0e00-\u0e7f]", 17, 35), ("[\u0900-\u097f]", 22, 42)]
OLD = [  # encodings of older programs: the letters outside ASCII in each language, the frequent ones first; earlier lines win a tie
    ("cp1252", "éàèêçùîôûëïâœ’«»°"), ("cp1252", "óáíéñúü¿¡’"), ("cp1252", "äüöß„“”–€"), ("cp1252", "ãçáéíóêõúâàô"), ("cp1252", "èàòùìéîº’"), ("cp1252", "åäöé"), ("cp1252", "øåæéö"), ("cp1252", "éàóèíçòúüï·’"),
    ("cp1254", "ıüşğçöİâîû"), ("cp1250", "ąłężśóćńź„”"), ("cp1250", "áíěéřčžšýůúťňóď„“"), ("cp1250", "éáöóőüíúűä„”"), ("cp1250", "ăîâşţéöüá„”"), ("cp1250", "čšžćđ"), ("cp1250", "áíčéšžúýľťôóňäďŕĺ"),
    ("cp1257", "ėšįųūžčąę„“"), ("cp1257", "āīēūšņļžčķģõ"), ("cp1257", "äõüöšž"), ("cp1252", "áíðéþöóæúý"),
    ("cp1251", "оеаинтсрвлкмдпуяыьгзбчйхжшюцщэфъё«»№–"), ("cp1251", "оаинвіертслкумдпзябьгйчїхцжєшюґщф«»№–"), ("cp1251", "аеоитнсрвлкдпмузгябъчцжйшхщюфь„“№–"), ("cp1251", "аоиенрсјтукдвлмпзбгчшцњхжћђљџф„“–"),
    ("cp1253", "αοιετσνηυρπκμλςάίόγέήδχώωύθφβξζψ«»΄"), ("cp1255", "יוהלארתבמשנדקחםפעגטסכןזךצףץ־’"), ("cp1256", "اليونمرتبهةدسعفأكقحجىشصطذخضإءزغئثظآؤ،؛؟ـًٌٍَُِّْ"),
    ("cp1256", "ایرندومهتبسشکلعزپگحخفقجآچطغصضذثئژظءأؤ،؛؟"), ("cp874", "านรเกอทงม่้ีัิสยลดวปคะบหตแขไชพใจ์ูุำธษณโซผภฟศญถฉฐฎฏฒฝฆฌฤๆฯฮ"),
    ("koi8-r", "оеаинтсрвлкмдпуяыьгзбчйхжшюцщэфъё"), ("cp866", "оеаинтсрвлкмдпуяыьгзбчйхжшюцщэфъё"), ("mac-roman", "éèàçêäüößôñáíóùûâîëïœãõåøæ’“”«»°"), ("cp850", "éèàçêäüößôñáíóùûâîëïãõåøæ«»°")]
ASIA = [  # where the everyday characters stand, and some very common ones
    ("cp949", 0xB0, 0xC8, "이다는을가에의한고지로사대기리시아도인스그자나해서일부정하라전원수상장보구동주비성명금국안신여제마우용화입경조은트드르니"),
    ("cp932", 0x88, 0x97, ""), ("gb18030", 0xB0, 0xD7, "的一是不了在人有我他这中大来上国个到说们为子和你地出道也时年得就那要下以生会自着去之过家学对可里后小么心多天而能好都然没日于起成事只作当想看文无开手用主行方又如前所本见经头面公同三已老从动两长知民样现分将外但身些与高意进把法此实回二理美点月明其种声全工己话儿者向情部正名定女问力机给等几很业最间新什打便位因重被走电四第门相次东政海口使教西再平真听世气信北少关并内加化由却代军产入先山五太水万市州省岛亚利尼斯名姓城金额价数量日期"),
    ("big5", 0xA4, 0xC6, "的一是不了在人有我他這中大來上國個到說們為子和你地出道也時年得就那要下以生會自著去之過家學對可里後小麼心多天而能好都然沒日於起成事只作當想看文無開手用主行方又如前所本見經頭面公同三已老從動兩長知民樣現分將外但身些與高意進把法此實回二理美點月明其種聲全工己話兒者向情部正名定女問力機給等幾很業最間新什打便位因重被走電四第門相次東政海口使教西再平真聽世氣信北少關並內加化由卻代軍產入先山五太水萬市州省島亞利尼斯姓城金額價數量期")]


def guesses(raw):
    """Readings of text that is not UTF-8, the best first: (score, encoding, text)."""
    out = []
    letters_of = lambda text: Counter("".join(set(text.replace("İ", "i").lower().split())))  # every word counts once
    for order, (enc, letters) in enumerate(OLD):
        try:
            text = raw.decode(enc)
        except UnicodeDecodeError:
            continue
        low = {c: n for c, n in letters_of(text).items() if ord(c) > 127 and c not in "\u00a0\u200e\u200f"} or {"": 1}
        good, top = (sum(w for c, w in low.items() if c in known) / sum(low.values()) for known in (letters, letters[:10]))
        latin = letters[0] < "\u0250"
        words = {w for w in re.findall(r"[^\W\d_]+", text) if not w.isascii()}
        strange = sum(bool(re.search(r"[^\x00-\x7f]{3}", w) if latin else re.search("[a-zA-Z]", w) or re.search(r"[а-яёіїєґα-ωάέήίόύώ][А-ЯЁІЇЄҐΑ-Ω]", w)) for w in words)
        shout = sum(w.isupper() and len(w) > 1 for w in words)
        out.append(((2 * good + top) / 3 - (strange + shout / 30) / (len(words) or 1) - order / 1000 - (enc in ("mac-roman", "cp850")) / 6, enc, text))
    for order, (enc, first, last, common) in enumerate(ASIA):
        try:
            text = raw.decode(enc)
        except UnicodeDecodeError:
            continue
        wide = {c: n for c, n in letters_of(text).items() if ord(c) > 127} or {"?": 1}
        usual = sum(w * (first <= c.encode(enc)[0] <= last or "\u3040" <= c <= "\u30ff" and enc == "cp932" or c in "、。，；：（）「」！？　・") for c, w in wide.items())
        top = sum(w for c, w in wide.items() if c in common or "\u3040" <= c <= "\u30ff")
        out.append(((2 * usual + top) / (3 * sum(wide.values())) - order / 1000, enc, text))
    best = {}
    for score, enc, text in sorted(out, key=lambda x: -x[0]):
        best.setdefault(enc, (score, enc, text))
    return list(best.values())


def ms(h, m, s, f):
    return ((int(h or 0) * 60 + int(m)) * 60 + int(s)) * 1000 + int(f.ljust(3, "0"))


def clock(t, vtt=False):
    t = max(int(t), 0)
    return f"{t // 3600000:02}:{t // 60000 % 60:02}:{t // 1000 % 60:02}{'.' if vtt else ','}{t % 1000:03}"


def read(path, encoding=None):
    raw = open(path, "rb").read()
    try:
        text = raw.decode(encoding or ("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"))
    except (UnicodeDecodeError, LookupError):
        found = guesses(raw)
        text = found[0][2] if found else raw.decode("cp1252", errors="replace")
        line = next((x.strip() for x in text.splitlines() if not x.isascii()), "")
        print(f"note: this is not UTF-8. It was read as {found[0][1] if found else 'cp1252'}: {line[:60]}\n      If that is no language, use --encoding with one of: {', '.join(e for _, e, _ in found[1:6])}")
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
    a = p.parse_args()
    cues, numbers = read(a.file, a.encoding)
    if not cues:
        sys.exit("error: no subtitles found in this file")
    words = re.findall(r"[^\W\d_]", "".join(c[2] for c in cues))
    pace = next((p[1:] for p in PACE if len(re.findall(p[0], "".join(words))) > 0.2 * len(words)), (20, 42))
    a.cps, a.line = a.cps or pace[0], a.line or pace[1]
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
