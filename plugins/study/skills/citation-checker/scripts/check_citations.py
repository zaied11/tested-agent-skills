#!/usr/bin/env python3
"""Compare the citations in a paper with its list of references, in any language.

  python check_citations.py paper.docx        (also .md and .txt)
"""
import argparse
import re
import sys
import unicodedata
import zipfile
from xml.etree import ElementTree

sys.stdout.reconfigure(encoding="utf-8")
MARKS = "".join(c for c in map(chr, range(0x300, 0x1E950)) if unicodedata.category(c)[0] == "M") + "\u200c\u200d"  # vowel signs, which \w leaves out
TITLES = """references|reference list|bibliography|works cited|literature cited|literature|sources|literaturverzeichnis|literatur|quellenverzeichnis|quellen|références|références bibliographiques|bibliographie|sources citées
referencias|referencias bibliográficas|bibliografía|obras citadas|fuentes|referências|referências bibliográficas|bibliografia|riferimenti|riferimenti bibliografici|fonti|literatuurlijst|literatuur|referenties|bronnen|bronnenlijst
literatura|spis literatury|źródła|список литературы|список использованной литературы|список источников|литература|библиография|источники|список літератури|список використаних джерел|література|джерела|kaynakça|kaynaklar|referanslar
daftar pustaka|daftar rujukan|referensi|rujukan|bibliografi|tài liệu tham khảo|referenser|källförteckning|litteraturförteckning|källor|litteraturliste|referencer|referanser|kilder|kildeliste|lähteet|lähdeluettelo|kirjallisuus
seznam literatury|použitá literatura|zdroje|zoznam literatúry|použitá literatúra|irodalomjegyzék|felhasznált irodalom|hivatkozások|bibliografie|referințe|surse|βιβλιογραφία|αναφορές|βιβλιογραφικές αναφορές|πηγές|литература|използвана литература
المراجع|قائمة المراجع|المصادر|المصادر والمراجع|المراجع والمصادر|ثبت المراجع|منابع|منابع و مآخذ|فهرست منابع|مراجع|مآخذ|حوالہ جات|کتابیات|ביבליוגרפיה|מקורות|רשימת מקורות|רשימה ביבליוגרפית
संदर्भ|संदर्भ सूची|संदर्भ ग्रंथ|ग्रंथसूची|सन्दर्भ|तथ्यसूत्र|গ্রন্থপঞ্জি|তথ্যসূত্র|บรรณานุกรม|เอกสารอ้างอิง|รายการอ้างอิง|参考文献|參考文獻|参考资料|參考資料|引用文献|引用文獻|文献|参考書目|참고문헌|참고 문헌|인용문헌|marejeleo|sanggunian"""
HEAD = re.compile(r"^\s*(?:#+\s*)?(?:[\divxIVX]+[.)]?\s+|第.章\s*)?\**(?:" + "|".join(re.escape(t) for t in re.split(r"[|\n]", TITLES)) + r")\**\s*:?\**\s*$", re.I)
AFTER = r"appendix|appendices|annex|anhang|annexe|anexo|apêndice|apéndice|allegato|bijlage|załącznik|приложени[ея]|додаток|ek(?:ler)?|lampiran|phụ lục|bilaga|liite|příloha|melléklet|anexă|παράρτημα|الملاحق|ملحق|پیوست|परिशिष्ट|ภาคผนวก|附录|附錄|付録|부록"
PLAIN = str.maketrans("（）［］【】〔〕，、；：．،؛", "()[][][],,;:.,;")
# "and" and "et al." in many languages; a letter such as y, e, i or a stands alone between spaces
AND = r"&|and|und|et|y|e|en|och|og|ja|i|a|în|și|ve|dan|và|и|та|і|й|και|و|और|एवं|ও|এবং|และ|na|at"
OTHERS = r"et al|et coll|y col|y cols|e col|u\. ?a|и др|та ін|і ін|i in|ve diğ|ve ark|vd|vb|dkk|m\. ?fl|ym|a kol|és mtsai|κ\. ?ά|וآخرون|وآخرون|و همکاران|و دیگران|ואח|आदि|প্রমুখ|และคณะ|외|등|cs|et ál"
JOINED = re.compile("[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af\u0e00-\u0eff]")  # scripts that write names without a space before the next word
YEAR = r"(?:1[6-9]|20)\d\d[a-z]?|n\.d\.|s\.f\.|s\.d\.|o\. ?J\.|б\. ?г\.|in press|en prensa|im Druck|sous presse|no prelo|в печати"
NAME = rf"[^\W\d_](?:[\w'’\-]|[{MARKS}])*"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def read(path):
    if path.lower().endswith(".docx"):
        try:
            root = ElementTree.fromstring(zipfile.ZipFile(path).read("word/document.xml"))
        except (zipfile.BadZipFile, KeyError, ElementTree.ParseError):
            sys.exit(f"error: {path} is not a readable Word file. An old .doc must be saved as .docx first")
        return ["".join(t.text or "" if t.tag == W + "t" else " " for t in p.iter() if t.tag in (W + "t", W + "tab", W + "br")) for p in root.iter(W + "p")]
    return open(path, encoding="utf-8-sig").read().splitlines()


def norm(name):
    return re.sub(rf"[^\w{MARKS}]", "", re.sub(r"['’]s$", "", name.strip().casefold()))


def entries(lines):
    """One string per reference, joining wrapped lines."""
    out = []
    for line in lines:
        if not line.strip():
            out.append("")
        elif not out or not out[-1] or re.match(rf"\s*(?:[-*•]\s|\[\d+\]|\d+[.)]\s|{NAME}(?: {NAME}){{0,2}}, )", line) or re.search(YEAR, out[-1]) and re.match(rf"\s*[^\W\d_a-z].*\(?(?:{YEAR})", line):
            out.append(line.strip())
        else:
            out[-1] += " " + line.strip()
    return [x for x in out if x]


def first_name(text):
    """The first author of a citation or an entry: a surname, or the name of an organization."""
    text = re.sub(r"^\s*(?:see also|see|e\.g\.,?|cf\.|i\.e\.,?|for example,?|as cited in|siehe|vgl\.|voir|véase|ver|см\.|انظر|见|參見|参见)\s+", "", text, flags=re.I)
    first = re.split(rf",|&| (?:{AND}) | [وו](?=\S)|,? (?:{OTHERS})(?!\w)|;|\(|・", text, flags=re.I)[0].rstrip(". ")
    if re.search("[\u3400-\u9fff]", first) and not re.search("[\u3040-\u309f]", first):
        first = re.split("(?<=.)[和与與及](?=.)|等$", first)[0]
    first = re.sub("(?<=[\u3400-\u9fff\u30a0-\u30ff])(?:ら|ほか|他|等)$", "", first)
    first = re.sub(r"^(?:[^\W\d_]\.[\s-]?){1,3}(?=[^\W\d_]{2})", "", first)  # J. K. Smith
    first = re.sub(rf"^((?:{NAME}[ -]){{1,3}}?)(?:[^\W\d_]\.[\s-]?){{1,3}}.*", r"\1", first).strip()  # Иванов И. И. Title
    first = re.sub(rf"^((?:{NAME}[ -]){{1,3}}?)[^\W\d_a-zа-яё]{{1,3}}$", r"\1", first).strip()  # Smith JK
    return norm(re.sub("(?<=[\uac00-\ud7af]{2})[와과]$", "", first.split(" ")[0] if re.search("[\uac00-\ud7af]", first) else first))


def leader(words):
    """The first of the names right before a year: Adams in "as Adams, Baker and Clark"."""
    parts = re.sub(rf" (?:{OTHERS})\.?$", "", words).split()
    at = len(parts) - 1
    while at > 0:
        step = 2 if at > 1 and re.fullmatch(AND, parts[at - 1]) else 1 if at < len(parts) - 1 and parts[at - 1].endswith(",") else 0
        if not step or parts[at - step][0].islower():
            break
        at -= step
    return parts[at].strip(",")


def alike(a, b):
    """The same name in another case: Иванова and Иванов. Chinese, Japanese, Korean and Thai names can stick to the words before them."""
    if JOINED.search(a):
        return min(len(a), len(b)) > 1 and (b in a or a in b)
    return bool(re.search("[\u0370-\u052f]", a)) and len(a) > 3 < len(b) and a[:max(4, len(b) - 3)] == b[:max(4, len(b) - 3)] and abs(len(a) - len(b)) < 4


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    a = p.parse_args()
    global YEAR
    lines = [unicodedata.normalize("NFC", x).translate(PLAIN) for x in read(a.file)]
    whole = "".join(lines)
    if re.search("[\u0e00-\u0e7f]", whole):
        YEAR = r"25\d\d|" + YEAR  # Buddhist years
    if re.search("[\u0600-\u06ff]", whole):
        YEAR = r"1[34]\d\d|" + YEAR  # Hijri and Iranian years
    at = next((i for i in range(len(lines) - 1, -1, -1) if HEAD.match(lines[i])), None)
    if at is None:
        sys.exit("error: no heading such as References, Bibliografía, Literatur or 参考文献 on a line of its own")
    end = next((i for i in range(at + 1, len(lines)) if re.match(rf"\s*(#+\s*)?({AFTER})(?![^\W\d_])", lines[i], re.I)), len(lines))
    body, refs, found = "\n".join(lines[:at]), entries(lines[at + 1:end]), []
    numbered = {int(m[1] or m[2]): r for r in refs if (m := re.match(r"\s*(?:\[(\d+)\]|(\d+)[.)]\s)", r))}
    marks = [m for m in re.finditer(r"\[(\d+(?:\s*[-–,;]\s*\d+)*)\]", body)]
    if numbered and marks:
        cited = []
        for m in marks:
            for part in re.split(r"[,;]", m[1]):
                ends = [int(x) for x in re.findall(r"\d+", part)]
                cited += range(ends[0], ends[-1] + 1)
        order = list(dict.fromkeys(cited))
        found += [f"cited, not in the list: [{n}]" for n in sorted(set(order) - set(numbered))]
        found += [f"in the list, never cited: [{n}] {numbered[n][:80]}" for n in sorted(set(numbered) - set(order))]
        jump = next((n for i, n in enumerate(order, 1) if n != i), None)
        if jump and not found:
            found.append(f"order: numbers should follow their first appearance, but [{jump}] comes too early or too late")
        total = len(order)
    else:
        listed, twice = {}, set()
        for r in refs:
            text = re.sub(r"^\s*(?:[-*•]\s|\[\d+\]|\d+[.)]\s)\s*", "", r)
            y = re.search(YEAR, text)
            k = (first_name(re.split(rf"\.?\s*\(?(?:{YEAR})", text)[0]), y[0] if y else "")
            if k in listed:
                twice.add(k)
            listed.setdefault(k, text)
        cited = {}
        for m in re.finditer(rf"\(([^()]*?\b(?:{YEAR})[^()]*)\)", body):
            before = re.search(rf"({NAME}(?:(?: (?:{OTHERS})\.?|,? (?:{AND}) {NAME}|・{NAME}|,? {NAME}){{0,4}}))\s*$", body[max(m.start() - 200, 0):m.start()])
            for i, piece in enumerate(m[1].split(";")):
                years = re.findall(YEAR, piece)
                who = re.split(rf",?\s*(?:{YEAR})", piece)[0].strip()
                if years and not re.search(r"[^\W\d_]", who) and before and not i:
                    words = before[1]
                    options = [first_name(words)] + [first_name(w) for w in (" ".join(words.split()[j:]) for j in range(1, len(words.split())))]
                    who = next((o for o in options if (o, years[0]) in listed), None) or next((o for o in reversed(options) if any(o == k[0] for k in listed)), first_name(leader(words)))
                elif years and re.search(r"[^\W\d_]", who):
                    who = first_name(who)
                else:
                    continue
                for y in years:
                    if who and len(who) > 1:
                        cited.setdefault((who, y), piece.strip() if not before or i or re.search(r"[^\W\d_]", piece.split(y)[0]) else f"{who.title()} ({y})")
        for k in [k for k in cited if k not in listed]:  # Иванова (2018) means the entry Иванов, 2018
            if same := next((u for u in listed if u[1] == k[1] and alike(k[0], u[0])), None):
                cited[same] = cited.pop(k)
        for u in listed:
            if u not in cited and JOINED.search(u[0]) and re.search(rf"{re.escape(u[0])}[^()\d]{{0,15}}\(?{re.escape(u[1])}", re.sub(r"\s", "", body)):
                cited[u] = f"{listed[u][:12]} ({u[1]})"
        missing, unused = [k for k in cited if k not in listed], [k for k in listed if k not in cited]
        for k in list(missing):
            other = next((u for u in unused if u[0] == k[0]), None)
            if other:
                found.append(f"different year: the text says {cited[k]}, the list has {listed[other][:70]}")
                missing.remove(k)
                unused.remove(other)
        found += [f"cited, not in the list: {cited[k]}" for k in missing]
        found += [f"in the list, never cited: {listed[k][:90]}" for k in unused]
        found += [f"twice in the list: {listed[k][:90]}" for k in twice]
        total = len(cited)
    print(f"{total} different citations in the text, {len(refs)} entries in the list\n")
    print("\n".join(found) if found else "Every citation has an entry, and every entry is cited.")
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
