#!/usr/bin/env python3
"""List the words of a text that are worth learning, most frequent first, in any language.

  python mine_words.py article.docx --known known.txt --top 30
  python mine_words.py film.srt --out words.xlsx --cards cards.txt

Reads text, subtitles (.srt, .vtt), e-books (.epub), Word, OpenDocument, web pages and PDF, in any encoding.
"""
import argparse
import re
import sys
import unicodedata
import warnings
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from files import read, save

MARKS = "".join(c for c in map(chr, range(0x300, 0x1E950)) if unicodedata.category(c)[0] == "M") + "\u200c\u200d"  # vowel signs, which \w leaves out
WORD = re.compile(rf"[^\W\d_](?:[^\W\d_]|[{MARKS}])*(?:['’][^\W\d_](?:[^\W\d_]|[{MARKS}])*)*")
END = r"(?<=[.!?…؟۔।॥։።])\s+|(?<=[。！？])\s*|\n{2,}"  # the ends of sentences in Latin, Arabic, Urdu, Hindi, Armenian, Ethiopic and Chinese writing
COMMON = {k: set(w.split()) for k, w in (line.split(": ", 1) for line in Path(__file__).with_name("common_words.txt").read_text(encoding="utf-8").splitlines())}
JOINED = [("ja", "Japanese", "[\u3040-\u30ff]", "janome"), ("zh", "Chinese", "[\u3400-\u9fff]", "jieba"), ("th", "Thai", "[\u0e00-\u0e7f]", "pythainlp")]


def splitter(text):
    """A function that lists the words of a sentence, and the language when a library had to split them: Chinese, Japanese and Thai have no spaces."""
    for code, language, letters, package in JOINED:
        runs = re.findall(letters.replace("[", "[\u3400-\u9fff") + "+" if language == "Japanese" else letters + "+", text)
        if len(re.findall(letters, text)) < 0.2 * len(re.findall(r"[^\W\d_]", text)) or sum(map(len, runs)) <= 3.5 * len(runs):
            continue  # not this language, or somebody has put spaces between the words already
        warnings.filterwarnings("ignore")
        try:
            if package == "janome":
                from janome.tokenizer import Tokenizer
                cut = Tokenizer().tokenize
                return lambda s: [t.base_form if t.base_form != "*" else t.surface for t in cut(s) if not re.match("助詞|助動詞|記号|接続詞|感動詞|その他", t.part_of_speech) and WORD.search(t.surface)], code
            if package == "jieba":
                import jieba
                jieba.setLogLevel(60)
                return lambda s: [w for w in jieba.cut(s) if WORD.fullmatch(w)], code
            from pythainlp.tokenize import word_tokenize
            return lambda s: [w for w in word_tokenize(s, keep_whitespace=False) if WORD.search(w)], code
        except ImportError:
            sys.exit(f"error: {language} is written without spaces between words. Run: pip install {package}. Without it, put a space between the words of the text first.")
    return lambda s: [m[0] for m in WORD.finditer(s)], None


def base_forms(w):
    """Likely English base forms, best first."""
    out = []
    if w.endswith("ies") and len(w) > 4:
        out.append(w[:-3] + "y")
    if w.endswith("ied") and len(w) > 4:
        out.append(w[:-3] + "y")
    for end in ("ing", "ed", "es", "s"):
        if w.endswith(end) and len(w) - len(end) >= 3:
            stem = w[:-len(end)]
            if end in ("ing", "ed") and stem[-1] == stem[-2]:
                out.append(stem[:-1])
            out += [stem, stem + "e"] if end != "s" else [stem]
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("--known", nargs="+", default=[], help="files with words to skip, one per line")
    p.add_argument("--top", type=int, default=30)
    p.add_argument("--out", "--csv", help="also write word, times and example into an .xlsx or .csv file")
    p.add_argument("--cards", metavar="FILE", help="also write the sentences with a gap as cards for the flashcard-builder skill")
    a = p.parse_args()
    text = unicodedata.normalize("NFC", read(a.file))
    if a.file.lower().endswith((".docx", ".odt")):  # every line is a paragraph
        text = text.replace("\n", "\n\n")
    if a.file.lower().endswith((".srt", ".vtt")):
        text = re.sub(r"(?m)^\s*(\d+|WEBVTT.*|.*-->.*)\s*$", "", text)
        text = re.sub(r"<[^>]+>|\{[^}]+\}", "", text)
        text = re.sub(r"\n(?=\s*\S)(?<![.!?…。！？؟۔।]\n)", " ", text)
    text = text.replace("’", "'")
    turkish = bool(re.search("[ığİ]", text))
    small = lambda w: (w.replace("İ", "i").replace("I", "ı") if turkish else w).lower()
    words_of, script = splitter(text)
    sentences = [re.sub(r"\s+", " ", s).strip() for s in re.split(END, text)]
    lists = [words_of(s) for s in sentences]
    count = Counter(small(w) for words in lists for w in words)
    if not count:
        sys.exit("error: no words in the file")
    total = sum(count.values())
    share = {k: sum(count[w] for w in words) / total for k, words in COMMON.items()}
    best, second = sorted(share, key=share.get, reverse=True)[:2]
    language = best if share[best] > 0.2 or share[best] > 0.1 and share[best] > 2.5 * share[second] else script
    common = COMMON.get(language, set())
    known = {small(unicodedata.normalize("NFC", w.strip())) for f in a.known for w in re.split("[\n,;]", read(f)) if w.strip()}
    names, lower, example, seen = Counter(), set(), defaultdict(list), defaultdict(Counter)
    for s, words in zip(sentences, lists):
        for i, w in enumerate(words):
            if w[0].isupper() and small(w) not in lower and i and not (common and language == "de"):  # German writes every noun with a capital
                names[small(w)] += 1
            elif not w[0].isupper():
                lower.add(small(w))
            example[small(w)].append((s, len(words)))
            seen[small(w)][w] += 1
    forms = defaultdict(list)
    for w in count:
        base = next((b for b in base_forms(w) if b in count or b in known or b in common), w) if language == "en" else w
        forms[base].append(w)
    fresh, understood = [], 0
    for base, group in forms.items():
        times = sum(count[w] for w in group)
        if base in common or base in known or any(w in known for w in group):
            understood += times
        elif all(w in names and w not in lower for w in group):
            understood += times
        elif len(base) > 2 or not base.isascii():
            options = {x for w in group for x in example[w]}
            best = min(options, key=lambda x: (not 5 <= x[1] <= 18, abs(x[1] - 9), x[0]))[0]
            show = base if base in lower or base not in seen else seen[base].most_common(1)[0][0]
            fresh.append((times, show, sorted(set(group) - {base}), best))
    fresh.sort(key=lambda x: (-x[0], x[1]))
    print(f"{total} words in the text, {len(fresh)} different ones may be new. Known, common or names: {understood / total * 100:.0f}% of the text")
    print(f"left out: the common words of the language {language!r}\n" if common else
          "note: there is no list of common words for this language. Write its 100 most common little words into a file, one per line, and add it with --known.\n")
    for times, base, others, best in fresh[:a.top]:
        print(f"{base}{' (' + ', '.join(others) + ')' if others else ''} | {times}x | {best[:200]}")
    if a.out:
        save(a.out, [["word", "times", "example"], *([b, t, s] for t, b, _, s in fresh[:a.top])], "Words")
    if a.cards:
        made = 0
        with open(a.cards, "w", encoding="utf-8") as f:
            for _, base, others, s in fresh[:a.top]:
                there = sorted({base, *others}, key=len, reverse=True)
                gap = re.sub(rf"(?<![^\W\d_])({'|'.join(map(re.escape, there))})(?![^\W\d_])" if not script else "|".join(map(re.escape, there)), "____", s, flags=re.I)
                if WORD.search(gap):  # a heading of one word leaves nothing to read
                    f.write(f"{gap.replace('|', '/')} | {base}\n")
                    made += 1
        print(f"\n{made} cards written to {a.cards}")


if __name__ == "__main__":
    main()
