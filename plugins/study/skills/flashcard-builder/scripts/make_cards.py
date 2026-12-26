#!/usr/bin/env python3
"""Check flashcards and write a file that Anki can import.

  python make_cards.py cards.txt -o deck.txt
  python make_cards.py words.csv -o deck.txt --both-ways

cards.txt: question | answer | tags          CSV: front, back, tags
"""
import argparse
import csv
import io
import re
import sys
import unicodedata

sys.stdout.reconfigure(encoding="utf-8")
MARKS = "".join(c for c in map(chr, range(0x300, 0x1E950)) if unicodedata.category(c)[0] == "M") + "\u200c\u200d"  # vowel signs, which \w leaves out
YES_NO = set("""yes no true false نعم لا صح خطأ صحيح ja nein wahr falsch richtig oui non vrai faux sí si verdadero falso sim não verdadeiro sì vero nee waar onwaar tak nie prawda fałsz
да нет верно неверно правда ложь так ні evet hayır doğru yanlış ya tidak bukan benar salah có không đúng sai हाँ हां नहीं सही गलत ग़लत হ্যাঁ না সত্য মিথ্যা بله خیر درست غلط نادرست ہاں نہیں
כן לא נכון ναι όχι σωστό λάθος 是 不是 对 错 對 錯 正确 错误 はい いいえ 正しい 네 예 아니요 아니오 맞다 틀리다 ใช่ ไม่ใช่ ถูก ผิด ndiyo hapana oo hindi igen nem igaz hamis ano ne da nu kyllä ei nej nei""".split())
key = lambda s: re.sub(rf"[^\w{MARKS}]+|_", " ", unicodedata.normalize("NFC", s).casefold()).strip()


def length(text):
    """About how many words. Chinese, Japanese, Thai, Khmer, Lao and Burmese do not separate them."""
    return len(text.split()) + len(re.findall("[\u3040-\u30ff\u3400-\u9fff]", text)) // 2 + len(re.findall("[\u0e00-\u0eff\u1000-\u109f\u1780-\u17ff]", text)) // 5


def read(path):
    text = open(path, encoding="utf-8-sig").read()
    if path.lower().endswith(".csv"):
        rows = list(csv.DictReader(io.StringIO(text, newline=""), delimiter=max(",;\t", key=text.split("\n", 1)[0].count), restval=""))
        if not rows or not {"front", "back"} <= set(rows[0]):
            sys.exit("error: the CSV needs the columns front and back (tags is optional)")
        return [(n, (r["front"] or "").strip(), (r["back"] or "").strip(), (r.get("tags") or "").strip()) for n, r in enumerate(rows, 2)]
    cards = []
    for n, line in enumerate(text.splitlines(), 1):
        if line.strip() and not line.startswith("#"):
            parts = [x.strip() for x in re.split("[|｜]", line)] + ["", ""]
            cards.append((n, parts[0], parts[1], parts[2]))
    return cards


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("-o", "--out", required=True)
    p.add_argument("--both-ways", action="store_true", help="also ask from the back to the front")
    a = p.parse_args()
    cards, good, broken, weak, seen = read(a.file), [], [], [], {}
    for n, front, back, tags in cards:
        if not front or not back:
            broken.append(f"line {n}: the {'question' if not front else 'answer'} is empty")
            continue
        if key(front) == key(back):
            broken.append(f"line {n}: question and answer are the same")
            continue
        k = key(front) or front
        if k in seen:
            same = key(seen[k][1]) == key(back)
            broken.append(f"line {n}: same question as line {seen[k][0]}" + ("" if same else " with a different answer"))
            continue
        seen[k] = (n, back)
        good.append((front, back, " ".join(filter(None, re.split(r"[,;،؛、，；\s]+", tags)))))
        words = length(back)
        items = len(re.split(r"[;؛；\n]|,(?!\d)|[،、，]", back))
        if items > 3:
            weak.append(f"line {n}: the answer lists {items} things; make a card for each")
        elif words > 20:
            weak.append(f"line {n}: the answer has {words} words; split it")
        if key(back) in YES_NO:
            weak.append(f"line {n}: the answer is only '{back}'; ask for the fact itself")
    if a.both_ways:
        good += [(b, f, t) for f, b, t in good]
    with open(a.out, "w", encoding="utf-8", newline="") as f:
        f.write("#separator:tab\n#html:false\n#columns:Front\tBack\tTags\n#tags column:3\n")
        csv.writer(f, delimiter="\t", lineterminator="\n").writerows(good)
    for title, items in (("left out", broken), ("worth improving", weak)):
        if items:
            print(f"{title}:", *(f"  {x}" for x in items), "", sep="\n")
    print(f"{len(good)} cards written to {a.out}")
    sys.exit(1 if broken or weak else 0)


if __name__ == "__main__":
    try:
        main()
    except (UnicodeDecodeError, csv.Error):
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
