#!/usr/bin/env python3
"""Find what is broken in a CSV file, and write a clean copy.

  python csv_doctor.py data.csv
  python csv_doctor.py data.csv --fix clean.csv
"""
import argparse
import csv
import io
import re
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")
csv.field_size_limit(10 ** 9)
NUMBER = re.compile(r"[+-]?(\d{1,3}([ ,.'’٬\u00a0\u202f])\d{3}(\2\d{3})*|\d{1,2}(?:,\d\d)+,\d{3}|\d+)([.,٫]\d+)?")  # 1,250.50 and 1.250,50 and India's 1,25,000
DATES = {"2026-12-31": r"\d{4}-\d{1,2}-\d{1,2}([T ].*)?", "31/12/2026": r"\d{1,2}/\d{1,2}/\d{2,4}", "31.12.2026": r"\d{1,2}\.\d{1,2}\.\d{2,4}",
         "31-12-2026": r"\d{1,2}-\d{1,2}-\d{2,4}", "31 Dec 2026": r"\d{1,2}[ .-]+(?:de )?[^\W\d_][^\d]{1,12}[ .-]\d{2,4}\D{0,3}", "2026年12月31日": r"\d{4}\s*[年년]\s*\d{1,2}\s*[月월]\s*\d{1,2}\s*[日일]?"}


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


def decode(raw, encoding=None):
    """(text, encoding, other readings of the first line with special letters)"""
    if encoding or raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode(encoding or "utf-16"), encoding or "utf-16", []
    try:
        return raw.decode("utf-8-sig"), "utf-8", []
    except UnicodeDecodeError:
        found = guesses(raw) or [(0, "cp1252", raw.decode("cp1252", errors="replace"))]
        show = lambda t: next((x.strip()[:70] for x in t.splitlines() if not x.isascii()), "")
        return found[0][2], found[0][1], [(e, show(t)) for _, e, t in found[:5]]


def separator(text):
    best, score = ",", -1
    for d in ",;\t|":
        sizes = Counter(len(r) for r in csv.reader(io.StringIO(text[:200_000], newline=""), delimiter=d) if r)
        size, n = sizes.most_common(1)[0] if sizes else (1, 0)
        s = (n / max(sum(sizes.values()), 1)) * min(size, 20) if size > 1 else 0
        if s > score:
            best, score = d, s
    return best


def lines(numbers, most=8):
    return ", ".join(map(str, numbers[:most])) + (f" and {len(numbers) - most} more" if len(numbers) > most else "")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("--fix", metavar="NEW_FILE")
    p.add_argument("--encoding", help="only when letters come out wrong; choose from the list that is printed")
    a = p.parse_args()
    try:
        text, enc, others = decode(open(a.file, "rb").read(), a.encoding)
    except (UnicodeDecodeError, LookupError):
        sys.exit(f"error: the file is not {a.encoding}")
    if not text.strip():
        sys.exit("error: the file is empty")
    sep = separator(text)
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=sep)
    rows, before = [], 0
    for r in reader:
        rows.append((before + 1, r))
        before = reader.line_num
    empty = [n for n, r in rows if not any(c.strip() for c in r)]
    rows = [(n, r) for n, r in rows if any(c.strip() for c in r)]
    head, body = [c.strip() for c in rows[0][1]], rows[1:]
    width, bad, notes = len(head), [], []
    shifted = [n for n, r in body if len(r) != width]
    if shifted:
        bad.append(f"shifted rows: the header has {width} columns, but not lines {lines(shifted)}")
    if enc != "utf-8":
        notes.append(f"encoding is {enc}, not UTF-8: letters may break in other programs")
    if "\ufffd" in text:
        bad.append(f"{text.count(chr(0xFFFD))} characters are already destroyed (shown as \ufffd)")
    twice = [h for h, n in Counter(head).items() if n > 1 and h]
    if twice:
        bad.append(f"column names used twice: {', '.join(twice)}")
    if "" in head:
        notes.append(f"column {head.index('') + 1} has no name")
    if empty:
        notes.append(f"{len(empty)} empty rows: lines {lines(empty)}")
    full = Counter(tuple(c.strip() for c in r) for _, r in body)
    again = sum(n - 1 for n in full.values() if n > 1)
    if again:
        notes.append(f"{again} rows are exact copies of another row")
    if any(c != c.strip() for _, r in body for c in r):
        notes.append("spaces before or after values, which break searches and joins")
    good = [(n, r) for n, r in body if len(r) == width]
    blank = []
    for i, name in enumerate(head):
        cells = [(n, r[i].strip()) for n, r in good if r[i].strip()]
        label = name or f"column {i + 1}"
        if not cells:
            if good:
                blank.append(i)
            continue
        cut = [n for n, c in cells if re.fullmatch(r"\d(?:[.,]\d+)?E\+\d+", c, re.I)]
        if cut:
            bad.append(f"{label}: long numbers cut by Excel (such as 1.23E+11) on lines {lines(cut)}")
        kinds = {k: [n for n, c in cells if re.fullmatch(rx, c)] for k, rx in DATES.items()}
        kinds = {k: v for k, v in kinds.items() if v}
        if sum(map(len, kinds.values())) > 0.6 * len(cells):
            if len(kinds) > 1:
                bad.append(f"{label}: dates in {len(kinds)} forms: " + "; ".join(f"{k} on {len(v)} lines (first {v[0]})" for k, v in kinds.items()))
            slashed = [[int(x) for x in re.findall(r"\d+", c)[:2]] for _, c in cells if re.fullmatch(DATES["31/12/2026"], c)]
            if slashed and all(x <= 12 and y <= 12 for x, y in slashed):
                notes.append(f"{label}: 03/04 could be 3 April or March 4; no line settles it")
            elif any(x > 12 for x, _ in slashed) and any(y > 12 for _, y in slashed):
                bad.append(f"{label}: some dates put the day first and some the month")
            continue
        numbers = [(n, c, NUMBER.fullmatch(c)) for n, c in cells]
        odd = [n for n, _, m in numbers if not m]
        if len(numbers) - len(odd) > 0.8 * len(cells):
            if odd:
                bad.append(f"{label}: text among the numbers on lines {lines(odd)}")
            ends = {m[4][0] for _, _, m in numbers if m and m[4]} - {"٫"}
            if len(ends) > 1:
                bad.append(f"{label}: both a point and a comma are used for decimals")
            if any(re.fullmatch(r"0\d+", c) for _, c in cells):
                notes.append(f"{label}: values start with 0; open the file with this column as text, or the zeros disappear")
            elif any(m and m[2] for _, _, m in numbers):
                notes.append(f"{label}: numbers contain thousands separators, so some programs read them as text")
        formula = [n for n, c in cells if c[0] in "=@" or (c[0] in "+-" and not re.fullmatch(r"[+-][\d\s().,/-]+%?", c))]
        if formula:
            notes.append(f"{label}: starts with = + - or @ on lines {lines(formula)}; a spreadsheet may run it as a formula")
    if blank:
        notes.append("empty columns: " + ", ".join(head[i] or str(i + 1) for i in blank))
    print(f"{len(body)} rows, {width} columns, separator {'tab' if sep == chr(9) else sep!r}, {enc}\n")
    print("\n".join([f"PROBLEM  {x}" for x in bad] + [f"note     {x}" for x in notes]) or "Nothing wrong found.")
    if len(others) > 1:
        print("\nThe file does not say which encoding it uses. Readings, the likeliest first; choose another with --encoding if the first is no language:")
        print("\n".join(f"  {e:10} {t}" for e, t in others))
    if a.fix:
        seen, names = Counter(), []
        for i, h in enumerate(head):
            h = h or f"column_{i + 1}"
            seen[h] += 1
            names.append(h if seen[h] == 1 else f"{h}_{seen[h]}")
        keep = [i for i in range(width) if i not in blank]
        with open(a.fix, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow([names[i] for i in keep])
            w.writerows([r[i].strip() for i in keep] if len(r) == width else [c.strip() for c in r] for _, r in body)
        print(f"\nclean copy written to {a.fix}" + (f"; repair lines {lines(shifted)} of the original by hand" if shifted else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    try:
        main()
    except csv.Error as e:
        sys.exit(f"error: this does not look like a CSV file ({e})")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
