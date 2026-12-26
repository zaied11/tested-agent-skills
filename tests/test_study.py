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


def test_plan_for_several_exams(run):
    topics = "subject;topic;hours;difficulty;done;exam\nMathe;Integrale;4,5;3;;15.02.2027\nMathe;Vektoren;3;2;1;15.02.2027\nPhysik;Optik;4;2;;18.02.2027\nPhysik;Wellen;3;3;yes;18.02.2027\nEnglisch;Wörter;6;1;;25.02.2027\n"
    args = ("study-planner/plan_study.py", "t.csv", "--start", "2027-02-04", "--hours", 1.5, "--hours-on", "sat=4", "--days-off", "sun")
    _, out = run(*args, "--out", "p.csv", ok=0, files={"t.csv": topics})
    total = lambda t: sum(float(x) for x in re.findall(rf"study: \w+, {t} \(([\d.]+) h\)", out))
    assert (total("Integrale"), total("Vektoren"), total("Optik"), total("Wellen"), total("Wörter")) == (4.5, 2, 4, 0, 6)
    days = re.findall(r"^\w{3} (\d{4}-\d\d-\d\d)  (.*)$", out, re.M)
    assert max(d for d, t in days if "study: Mathe" in t) < "2027-02-12" and [t for d, t in days if d == "2027-02-15"] == ["EXAM Mathe"] and not any(date.fromisoformat(d).weekday() == 6 for d, _ in days)
    assert all(sum(float(x) for x in re.findall(r"\(([\d.]+) h\)", t)) <= (4 if date.fromisoformat(d).weekday() == 5 else 1.5) for d, t in days)
    assert (run.dir / "p.csv").read_text(encoding="utf-8-sig").count("EXAM") == 3 and "1 finished already" in out
    assert "no exam date" in run("study-planner/plan_study.py", "u.csv", ok=1, files={"u.csv": "topic,hours\nA,1\n"})[1]


def test_quiz_on_paper(run):
    run("quiz-page-builder/build_quiz.py", "q.csv", "--lang", "ru", "--paper", "p.html", ok=0, files={"q.csv": "question,correct,wrong1,wrong2\n1<2?,да,нет,не знаю\n2+2?,4,3,5\n"})
    page = (run.dir / "p.html").read_text(encoding="utf-8")
    sheet, key = page.split('<div id="key">')
    assert "1&lt;2?" in sheet and sheet.count("<b>А)</b>") == 2 and "Правильный ответ" in key and "Правильный" not in sheet
    for n, right in ((1, "да"), (2, "4")):
        letter = re.search(rf"<li>{n}\. <b>(.)</b> <bdi>{right}</bdi>", key)[1]
        assert f"<b>{letter})</b><bdi>{right}</bdi>" in sheet.split(f"<p>{n}. ")[1].split("</section>")[0]


def test_cards_for_a_phone_and_for_other_apps(run):
    s = "flashcard-builder/make_cards.py"
    run(s, "w.csv", "-o", "c.html", "--columns", "front=Wort, back=Sinn", "--title", "كلمات <1>", ok=0, files={"w.csv": "Wort;Sinn\nHaus;</script>house\nبيت;منزل\n"})
    page = (run.dir / "c.html").read_text(encoding="utf-8")
    assert 'dir="rtl"' in page and page.count("</script>") == 1 and "كلمات &lt;1&gt;" in page and '["Haus", "\\u003c/script>house"]' in page
    run(s, "w.csv", "-o", "c.csv", "--columns", "front=Wort, back=Sinn", ok=0)
    assert (run.dir / "c.csv").read_text(encoding="utf-8-sig").splitlines()[2] == "بيت,منزل,"


def test_words_from_a_word_file_as_gaps(run):
    from test_docs import docx
    out = run("vocabulary-miner/mine_words.py", "a.docx", "--cards", "c.txt", ok=0, files={"a.docx": docx("The harbor was crowded.", "Harbor", "Sailors like every harbor.")})[1]
    cards = (run.dir / "c.txt").read_text(encoding="utf-8").splitlines()
    assert "harbor | 3x" in out and any(re.fullmatch(r"(The|Sailors like every) ____( was crowded)?\. \| harbor", c) for c in cards) and not any(c.startswith("____ |") for c in cards)


def test_citations_in_footnotes(run):
    w = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    p = lambda t: f"<w:p><w:r><w:t>{t}</w:t></w:r></w:p>"
    with zipfile.ZipFile(run.dir / "p.docx", "w") as z:
        z.writestr("word/document.xml", f"<w:document {w}><w:body>" + "".join(map(p, ["Sleep helps (Smith, 2020).", "References", "Lee, K. (2019). Dreams. Journal, 2, 1-9.", "Smith, J. (2020). Sleep. Journal, 1, 1-9."])) + "</w:body></w:document>")
        z.writestr("word/footnotes.xml", f"<w:footnotes {w}><w:footnote>{p('See also (Lee, 2019).')}</w:footnote></w:footnotes>")
    assert "Every citation has an entry" in run("citation-checker/check_citations.py", "p.docx", ok=0)[1]
