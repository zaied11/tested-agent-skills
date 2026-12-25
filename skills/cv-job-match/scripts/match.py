#!/usr/bin/env python3
"""List what a job ad asks for and what a CV already shows.

  python match.py cv.docx job.txt
"""
import argparse
import re
import sys
import zipfile
from collections import Counter
from xml.etree import ElementTree

sys.stdout.reconfigure(encoding="utf-8")
STOP = set("""a about above after all also an and any are as at be been being both but by can candidate candidates company day days do does each either
etc every experience for from full good great have help how i if ideal in including into is it its job join know knowledge least like look looking
make may more most must new no not of offer on one or other our out over part per plus position preferred role should skills so some strong such team
than that the their them then there they this through time to together under up use using very want we well what when where which who will with
within work working would year years you your und der die das mit für von zu im in den ein eine wir du sie ist oder auf als bei des
في من على إلى عن مع أو و أن التي الذي هذا هذه كل خلال لدى لدينا يجب أكثر سنوات سنة خبرة العمل الوظيفة المهارات القدرة""".split())
TOKEN = re.compile(r"[^\W_](?:[\w+#]|[./&'’-](?=\w))*")
ENDS = ("ations", "ation", "ments", "ment", "ings", "ing", "ers", "ies", "ed", "er", "es", "s", "e", "y")


def read(path):
    if path.lower().endswith(".docx"):
        w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        try:
            root = ElementTree.fromstring(zipfile.ZipFile(path).read("word/document.xml"))
        except (zipfile.BadZipFile, KeyError, ElementTree.ParseError):
            sys.exit(f"error: {path} is not a readable Word file. An old .doc must be saved as .docx first")
        return "\n".join("".join(t.text or "" for t in p.iter(w + "t")) for p in root.iter(w + "p"))
    if path.lower().endswith(".pdf"):
        sys.exit("error: PDF is not supported; export it as Word or copy the text into a .txt file")
    return open(path, encoding="utf-8-sig").read()


def stem(w):
    w = w.lower().replace("’", "'")
    w = re.sub(r"^(وال|بال|لل|ال)(?=\w{3})", "", w)
    for e in ENDS:
        if w.endswith(e) and len(w) - len(e) >= 4 and w.isalpha():
            return w[:-len(e)]
    return w


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cv")
    p.add_argument("job")
    p.add_argument("--top", type=int, default=25)
    a = p.parse_args()
    cv, job = read(a.cv), read(a.job)
    have = {stem(t) for t in TOKEN.findall(cv)} | {stem(x) for t in TOKEN.findall(cv) for x in re.split(r"[/&-]", t) if x}
    cv_flat = " ".join(stem(t) for t in TOKEN.findall(cv))
    score, where, shown, listed = Counter(), {}, {}, False
    for line in job.splitlines():
        words = TOKEN.findall(line)
        bullet = bool(re.match(r"\s*(?:[-*•·▪◦–]|\d+[.)])\s", line))
        if words and not bullet:
            listed = bool(re.search(r"require|qualif|must have|you have|your profile|you bring|anforderung|profil|متطلبات|المؤهلات|الشروط", line, re.I)) and len(words) < 9
        for i, w in enumerate(words):
            tech = bool(re.search(r"[+#\d]|.[A-Z]|\w[./]\w", w)) and not w.replace(".", "").replace(",", "").isdigit()
            if w.lower() in STOP or (len(w) < 4 and not tech):
                continue
            k = stem(w)
            score[k] += 1 + 2 * tech + 2 * (bullet or listed)
            shown.setdefault(k, w)
            where.setdefault(k, line.strip())
            if i + 1 < len(words) and words[i + 1].lower() not in STOP and len(words[i + 1]) > 3 and f"{w} {words[i + 1]}" in line:
                pair = f"{k} {stem(words[i + 1])}"
                score[pair] += 1
                shown.setdefault(pair, f"{w} {words[i + 1]}")
                where.setdefault(pair, line.strip())
    count = Counter(" ".join(stem(t) for t in TOKEN.findall(job)).split())
    terms = [(s, k) for k, s in score.items() if (s >= 3 if " " in k else s >= 3 or count[k] >= 2)]
    if not terms:
        sys.exit("error: the job ad is too short to compare")
    terms.sort(key=lambda x: (-x[0], x[1]))
    found = [shown[k] for _, k in terms if (k in cv_flat if " " in k else k in have)]
    missing = [(shown[k], where[k]) for _, k in terms if not (k in cv_flat if " " in k else k in have)]
    print(f"{len(TOKEN.findall(cv))} words in the CV, {len(terms)} important terms in the ad: {len(found)} are in the CV, {len(missing)} are not\n")
    print("not in the CV yet:")
    for word, line in missing[:a.top]:
        print(f"  {word}  <- {line[:110]}")
    print("\nalready there: " + (", ".join(found[:40]) or "nothing"))


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
