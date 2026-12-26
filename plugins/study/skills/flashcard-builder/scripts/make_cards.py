#!/usr/bin/env python3
"""Check flashcards and write a file for Anki, for other apps, or a page that works on every phone.

  python make_cards.py cards.txt -o deck.txt                          for Anki
  python make_cards.py words.xlsx -o cards.html --both-ways           one page to practice with, offline; send it like a photo
  python make_cards.py cards.txt -o cards.csv                         for Quizlet, Excel and other apps

cards.txt: question | answer | tags          Excel, OpenDocument or CSV: front, back, tags
"""
import argparse
import csv
import html
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from files import fields, load, read, save

MARKS = "".join(c for c in map(chr, range(0x300, 0x1E950)) if unicodedata.category(c)[0] == "M") + "\u200c\u200d"  # vowel signs, which \w leaves out
YES_NO = set("""yes no true false نعم لا صح خطأ صحيح ja nein wahr falsch richtig oui non vrai faux sí si verdadero falso sim não verdadeiro sì vero nee waar onwaar tak nie prawda fałsz
да нет верно неверно правда ложь так ні evet hayır doğru yanlış ya tidak bukan benar salah có không đúng sai हाँ हां नहीं सही गलत ग़लत হ্যাঁ না সত্য মিথ্যা بله خیر درست غلط نادرست ہاں نہیں
כן לא נכון ναι όχι σωστό λάθος 是 不是 对 错 對 錯 正确 错误 はい いいえ 正しい 네 예 아니요 아니오 맞다 틀리다 ใช่ ไม่ใช่ ถูก ผิด ndiyo hapana oo hindi igen nem igaz hamis ano ne da nu kyllä ei nej nei""".split())
key = lambda s: re.sub(rf"[^\w{MARKS}]+|_", " ", unicodedata.normalize("NFC", s).casefold()).strip()


def length(text):
    """About how many words. Chinese, Japanese, Thai, Khmer, Lao and Burmese do not separate them."""
    return len(text.split()) + len(re.findall("[\u3040-\u30ff\u3400-\u9fff]", text)) // 2 + len(re.findall("[\u0e00-\u0eff\u1000-\u109f\u1780-\u17ff]", text)) // 5


PAGE = """<!DOCTYPE html>
<html dir="@DIR@">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@TITLE@</title>
<style>
:root{--ink:#1c2430;--soft:#5b6675;--paper:#f6f7f9;--card:#fff;--line:#d5dae1;--main:#1f5fbf;--good:#17713a;--bad:#b3261e}
@media(prefers-color-scheme:dark){:root{--ink:#e8ebf0;--soft:#a5afbd;--paper:#14181e;--card:#1d232b;--line:#39424e;--main:#8db8ff;--good:#7dd89b;--bad:#ff9d94}}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:flex;flex-direction:column;background:var(--paper);color:var(--ink);font:1.1rem/1.5 system-ui,"Segoe UI",Tahoma,sans-serif}
header,footer{padding:1rem;display:flex;justify-content:space-between;align-items:center;gap:1rem;max-width:42rem;width:100%;margin:0 auto}
h1{font-size:1.1rem;margin:0}#left{color:var(--soft)}
button{font:inherit;color:inherit;cursor:pointer;border-radius:14px;border:2px solid var(--line);background:var(--card)}
button:focus-visible{outline:3px solid var(--main);outline-offset:3px}
#card{flex:1;max-width:40rem;width:calc(100% - 2rem);margin:0 auto;padding:1.5rem;font-size:1.6rem;overflow-wrap:anywhere;white-space:pre-line}
#card.back{border-color:var(--main)}
#card small{display:block;color:var(--soft);font-size:1rem;margin-bottom:1rem}
footer button{flex:1;font-size:1.6rem;padding:.5rem}
#no{color:var(--bad)}#yes{color:var(--good)}
</style>
</head>
<body>
<header><h1>@TITLE@</h1><span id="left" role="status"></span></header>
<button id="card" type="button" aria-live="polite"></button>
<footer><button id="no" type="button" aria-label="again">↻</button><button id="yes" type="button" aria-label="known">✓</button></footer>
<script>
const cards = @DATA@, place = "cards:" + @KEY@;
const $ = id => document.getElementById(id), mix = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
let known = new Set(), pile = [], open = false;
try { known = new Set(JSON.parse(localStorage.getItem(place) || "[]")); } catch (e) {}
const keep = () => { try { localStorage.setItem(place, JSON.stringify([...known])); } catch (e) {} };
function fill() { pile = mix(cards.map((_, i) => i).filter(i => !known.has(cards[i].join("|")))); }
function show() {
  $("left").textContent = (cards.length - pile.length) + " / " + cards.length;
  const c = $("card"); c.replaceChildren(); c.className = open ? "back" : "";
  $("no").hidden = $("yes").hidden = !open;
  if (!pile.length) { c.textContent = "🎉"; return; }
  const [q, a] = cards[pile[0]];
  if (open) { const s = document.createElement("small"); s.dir = "auto"; s.textContent = q; c.append(s); }
  const t = document.createElement("div"); t.dir = "auto"; t.textContent = open ? a : q; c.append(t);
}
$("card").onclick = () => { if (!pile.length) { known.clear(); keep(); fill(); open = false; } else open = !open; show(); };
$("no").onclick = () => { const i = pile.shift(); pile.splice(Math.min(pile.length, 3 + Math.floor(Math.random() * 3)), 0, i); open = false; show(); $("card").focus(); };
$("yes").onclick = () => { known.add(cards[pile.shift()].join("|")); keep(); open = false; show(); $("card").focus(); };
document.onkeydown = e => { if (e.key === "ArrowRight" && open) $("yes").click(); if (e.key === "ArrowLeft" && open) $("no").click(); };
fill(); show();
</script>
</body>
</html>
"""


def page(cards, title):
    """All cards in one web page: tap to turn a card, then say whether it was known. Unknown cards come back after a few others."""
    safe = lambda v: json.dumps(v, ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", "\\u2028")
    way = Counter(unicodedata.bidirectional(c) in ("R", "AL") for c in title if c.isalpha())
    out = PAGE
    for k, v in (("@DIR@", "rtl" if way[True] > way[False] else "ltr"), ("@TITLE@", html.escape(title)), ("@KEY@", safe(title)), ("@DATA@", safe([[f, b] for f, b, _ in cards]))):
        out = out.replace(k, v)
    return out


def cards_in(path, columns):
    """[(line, front, back, tags)]"""
    if load(path)[0] in ("xlsx", "ods", "xls") or path.lower().endswith((".csv", ".tsv")) or columns:
        return [(n, r["front"], r["back"], r.get("tags", "")) for n, r in fields(path, ("front", "back"), columns)]
    cards = []
    for n, line in enumerate(read(path).splitlines(), 1):
        if line.strip() and not line.startswith("#"):
            parts = [x.strip() for x in re.split("[|｜]" if re.search("[|｜]", line) else "\t", line)] + ["", ""]
            cards.append((n, parts[0], parts[1], parts[2]))
    return cards


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("-o", "--out", required=True, help="deck.txt for Anki, cards.html to practice at once, or cards.csv and cards.xlsx for other apps")
    p.add_argument("--title", default="", help="title of the page")
    p.add_argument("--columns", help='other column names in the file, such as "front=Wort, back=Bedeutung"')
    p.add_argument("--both-ways", action="store_true", help="also ask from the back to the front")
    a = p.parse_args()
    cards, good, broken, weak, seen = cards_in(a.file, a.columns), [], [], [], {}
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
    if not good:
        sys.exit("error: no card is complete" + "".join(f"\n  {x}" for x in broken))
    if a.out.lower().endswith((".csv", ".xlsx")):
        save(a.out, [["front", "back", "tags"], *map(list, good)], "Cards")
    else:
        with open(a.out, "w", encoding="utf-8", newline="") as f:
            if a.out.lower().endswith((".html", ".htm")):
                f.write(page(good, a.title or Path(a.file).stem))
            else:
                f.write("#separator:tab\n#html:false\n#columns:Front\tBack\tTags\n#tags column:3\n")
                csv.writer(f, delimiter="\t", lineterminator="\n").writerows(good)
    for title, items in (("left out", broken), ("worth improving", weak)):
        if items:
            print(f"{title}:", *(f"  {x}" for x in items), "", sep="\n")
    print(f"{len(good)} cards written to {a.out}")
    sys.exit(1 if broken or weak else 0)


if __name__ == "__main__":
    main()
