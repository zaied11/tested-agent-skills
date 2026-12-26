import json
import re
import zipfile
from datetime import date


def test_cards(run):
    text = "# comment\nCapital of Iraq? | Baghdad | geo\ncapital of iraq | Basra\nCauses of WW1? | a, b, c, d\nIs it so? | yes\nempty |\nWord\tx | a \"quoted\" one | t1, t2\n"
    _, out = run("flashcard-builder/make_cards.py", "c.txt", "-o", "d.txt", "--both-ways", ok=1, files={"c.txt": text})
    assert "line 3: same question as line 2 with a different answer" in out and "line 4: the answer lists 4 things" in out and "line 5" in out and "line 6: the answer is empty" in out
    deck = (run.dir / "d.txt").read_text(encoding="utf-8").splitlines()
    assert deck[:4] == ["#separator:tab", "#html:false", "#columns:Front\tBack\tTags", "#tags column:3"] and len(deck) == 4 + 8
    assert deck[4] == "Capital of Iraq?\tBaghdad\tgeo" and "Baghdad\tCapital of Iraq?\tgeo" in deck and "t1 t2" in deck[7]


def test_study_plan(run):
    topics = "topic,hours,difficulty\nEasy,2,1\nHard,4,3\nMiddle,3,\n"
    args = ("t.csv", "--start", "2027-01-03", "--exam", "2027-01-31", "--hours", 1.5, "--days-off", "fri")
    _, out = run("study-planner/plan_study.py", *args, "--csv", "p.csv", ok=0, files={"t.csv": topics})
    days = re.findall(r"^(\w{3}) (\d{4}-\d\d-\d\d)  (.*)$", out, re.M)
    assert not any(d == "Fri" for d, _, _ in days) and days[0][2].startswith("study: Hard (1.5 h)")
    total = lambda t, kind: sum(float(x) for _, _, text in days for x in re.findall(rf"{kind}: {t} \(([\d.]+) h\)", text))
    assert (total("Hard", "study"), total("Middle", "study"), total("Easy", "study")) == (4, 3, 2)
    assert all(sum(float(x) for x in re.findall(r"\(([\d.]+) h\)", text)) <= 1.5 for _, _, text in days)
    done = max(d for _, d, t in days if "study: Hard" in t)
    first = min(d for _, d, t in days if "review: Hard" in t)
    assert (date.fromisoformat(first) - date.fromisoformat(done)).days <= 2 and "mixed practice" in days[-1][2] and days[-1][1] == "2027-01-30"
    assert (run.dir / "p.csv").read_text(encoding="utf-8-sig").splitlines()[-1] == "EXAM,2027-01-31,"
    _, out = run("study-planner/plan_study.py", "t.csv", "--start", "2027-01-24", "--exam", "2027-01-31", "--hours", 1, ok=1)
    assert "does not fit" in out and re.search(r"[\d.]+ hours more on every study day would be enough", out)


def test_vocabulary(run):
    srt = ("1\n00:00:01,000 --> 00:00:03,000\n<i>The harbor was crowded.</i>\n\n2\n00:00:04,000 --> 00:00:06,000\nSailors walked to the harbor\nand Layla waved to Layla.\n\n"
           "3\n00:00:07,000 --> 00:00:08,000\nThey kept walking. Harbors sleep.\n")
    _, out = run("vocabulary-miner/mine_words.py", "f.srt", "--known", "k.txt", "--csv", "w.csv", ok=0, files={"f.srt": srt, "k.txt": "sleep\n"})
    assert "harbor (harbors) | 3x |" in out and "layla" not in out.split("\n\n")[1] and "sleep |" not in out and "00:00" not in out
    assert "walk" in out and "Sailors walked to the harbor and Layla waved to Layla." in out


def test_quiz(run):
    good = "question,correct,wrong1,wrong2,explanation\n2+2?,4,3,5,Basic </script><b>\nما عاصمة العراق؟,بغداد,البصرة,أربيل,\n"
    _, out = run("quiz-page-builder/build_quiz.py", "q.csv", "-o", "q.html", "--lang", "ar", "--title", "A & B", ok=0, files={"q.csv": good})
    page = (run.dir / "q.html").read_text(encoding="utf-8")
    assert 'dir="rtl"' in page and "A &amp; B" in page and page.count("</script>") == 1 and "@" not in re.sub(r"@media", "", page)
    assert json.loads(re.search(r"const items = (\[.*?\]), words", page)[1])[1]["a"] == "بغداد" and "1 questions have no explanation" in out
    assert "two answers are the same" in run("quiz-page-builder/build_quiz.py", "b.csv", ok=1, files={"b.csv": "question,correct,wrong1\nx,A,a\n"})[1]


def test_citations_author_year(run):
    paper = """# Study
Smith (2020) found it. Others agree (Jones & Lee, 2019; Brown et al., 2021a), see also (World Health Organization, 2018).
As Garcia and Lopez (2015) show, and O'Neil's (2011) view. A plain year (2020) is not a citation, nor is "in Basra (2003)".
Unlisted people (Nobody, 1999).

## References
Brown, A., Green, B., & Blue, C. (2021a). A long title that
wraps over two lines. Journal, 3(2), 1-9.
Garcia, M., & Lopez, R. (2016). Title. Press.
Jones, B., & Lee, C. (2019). Title 2001. Press.
O'Neil, D. (2011). Title.
Smith, J. (2020). Title.
Unused, U. (2000). Never mentioned.
World Health Organization. (2018). Report.
"""
    _, out = run("citation-checker/check_citations.py", "p.md", ok=1, files={"p.md": paper})
    assert "different year" in out and "Garcia" in out and "cited, not in the list: Nobody, 1999" in out and "never cited: Unused, U." in out
    assert "7 entries" in out and not re.search(r"(not in the list|never cited): .*(Smith|Jones|Brown|World|O'Neil|Lee)", out), out


def test_citations_numbered_docx(run):
    ns = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    para = lambda t: f"<w:p><w:r><w:t>{t}</w:t></w:r></w:p>"
    xml = f"<w:document {ns}><w:body>" + "".join(map(para, ["First [1], then [2-4] and [6].", "References", "[1] A.", "[2] B.", "[3] C.", "[4] D.", "[5] E."])) + "</w:body></w:document>"
    with zipfile.ZipFile(run.dir / "p.docx", "w") as z:
        z.writestr("word/document.xml", xml)
    _, out = run("citation-checker/check_citations.py", "p.docx", ok=1)
    assert "not in the list: [6]" in out and "never cited: [5]" in out and "5 different citations" in out
