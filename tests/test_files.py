"""The shared helpers: people bring Excel, OpenDocument, Word, web pages, e-books and CSV files of every age, and the skills must read them as a person does."""
import csv
import io
import random
import re
import zipfile
from datetime import date, datetime
from decimal import Decimal

import pytest
from conftest import ROOT, load

F, N = load("shared/files.py"), load("shared/figures.py")
MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"


def pack(path, parts):
    with zipfile.ZipFile(path, "w") as z:
        for name, text in parts.items():
            z.writestr(name, text)
    return str(path)


def workbook(path, sheets, shared=(), styles="", props=""):
    """A small .xlsx written by hand, as other programs write it: with shared texts, gaps and formats."""
    names = "".join(f'<sheet name="{n}" sheetId="{i}" r:id="rId{i}"{state}/>' for i, (n, _, state) in enumerate(sheets, 1))
    rels = "".join(f'<Relationship Id="rId{i}" Type="x/worksheet" Target="worksheets/s{i}.xml"/>' for i in range(1, len(sheets) + 1))
    return pack(path, {
        "[Content_Types].xml": "<Types/>", "xl/workbook.xml": f'<workbook xmlns="{MAIN}" xmlns:r="http://r">{props}<sheets>{names}</sheets></workbook>',
        "xl/_rels/workbook.xml.rels": f"<Relationships>{rels}</Relationships>", "xl/styles.xml": f'<styleSheet xmlns="{MAIN}">{styles}</styleSheet>',
        "xl/sharedStrings.xml": f'<sst xmlns="{MAIN}">{"".join(shared)}</sst>',
        **{f"xl/worksheets/s{i}.xml": f'<worksheet xmlns="{MAIN}"><sheetData>{xml}</sheetData></worksheet>' for i, (_, xml, _) in enumerate(sheets, 1)}})


LOOK = ('<numFmts><numFmt numFmtId="170" formatCode="[h]:mm"/><numFmt numFmtId="171" formatCode="00000"/><numFmt numFmtId="172" formatCode="#,##0.00&quot; days&quot;"/></numFmts>'
        '<cellXfs>' + "".join(f'<xf numFmtId="{n}"/>' for n in (0, 14, 22, 10, 170, 171, 172, 20)) + "</cellXfs>")


def test_cells_of_excel_as_a_person_sees_them(tmp_path, capsys):
    shared = ["<si><t>Name</t></si>", "<si><r><t>Mül</t></r><r><t>ler</t></r><rPh><t>x</t></rPh></si>"]
    cells = ('<row r="2"><c r="A2" t="s"><v>0</v></c><c r="C2" t="inlineStr"><is><t>b</t></is></c></row>'
             '<row r="4"><c r="A4" t="s"><v>1</v></c><c r="B4" s="1"><v>46382</v></c><c r="C4" s="2"><v>46382.75</v></c><c r="D4" s="3"><v>0.195</v></c><c r="E4" s="4"><v>1.5625</v></c><c r="F4" s="5"><v>1067</v></c>'
             '<c r="G4" s="6"><v>1.234</v></c><c r="H4" s="7"><v>0.75</v></c><c r="I4" t="b"><v>1</v></c><c r="J4" t="str"><f>A1</f><v>x</v></c><c r="K4"><v>0.1</v></c><c r="L4"><f>1+1</f></c></row>')
    file = workbook(tmp_path / "a.xlsx", [("Hidden", "<row r='1'><c r='A1'><v>1</v></c></row>", ' state="hidden"'), ("Data", cells, "")], shared, LOOK)
    assert F.rows(file) == [(2, ["Name", "", "b"]), (4, ["Müller", "2026-12-26", "2026-12-26 18:00", "19.5%", "37:30", "01067", "1.2340", "18:00", "TRUE", "x", "0.1", ""])]
    said = capsys.readouterr().err
    assert "read the sheet Data" in said and "1 cells hold formulas without a result" in said
    assert F.rows(file + "#Hidden") == [(1, ["1"])]
    with pytest.raises(SystemExit, match="there is no sheet Gone. Found: Data, Hidden"):
        F.rows(file + "#Gone")


def test_dates_of_old_mac_files(tmp_path):
    file = workbook(tmp_path / "m.xlsx", [("S", '<row r="1"><c r="A1" s="1"><v>44920</v></c></row>', "")], (), LOOK, '<workbookPr date1904="1"/>')
    assert F.rows(file) == [(1, ["2026-12-26"])]


def test_excel_that_is_written_can_be_read(tmp_path):
    rng, lines = random.Random(5), [["Name", "When", "Amount", "Text"]]
    for i in range(300):
        lines.append([f"n{i} <&> é ق 漢", date(1950 + i % 100, 1 + i % 12, 1 + i % 28), Decimal(rng.randrange(-10 ** 9, 10 ** 9)) / 1000, rng.choice(["007", "1,5", "=1+1", " x ", "a\nb"])])
    F.save(tmp_path / "x.xlsx", lines)
    F.save(tmp_path / "x.csv", lines)
    book, plain = F.rows(str(tmp_path / "x.xlsx")), F.rows(str(tmp_path / "x.csv"))
    assert len(book) == len(plain) == len(lines)
    for want, (_, got), (_, text) in zip(lines[1:], book[1:], plain[1:]):
        assert got[0] == want[0] == text[0] and got[1] == str(want[1]) == text[1] and N.number(got[2]) == want[2] and got[3] == want[3] == text[3]


def test_excel_that_other_programs_write(tmp_path):
    openpyxl = pytest.importorskip("openpyxl")
    b = openpyxl.Workbook()
    b.active.append(["Total", 1.234, 1250, True, None, date(2026, 12, 26), datetime(2026, 12, 26, 18, 30), "  "])
    b.active["A3"] = "last"
    b.save(tmp_path / "o.xlsx")
    assert F.rows(str(tmp_path / "o.xlsx")) == [(1, ["Total", "1.2340", "1250", "TRUE", "", "2026-12-26", "2026-12-26 18:30", "  "][:8]), (3, ["last"])]
    F.save(tmp_path / "s.xlsx", [["اسم", "سعر"], ["شاي", Decimal("1.5")], ["قهوة", date(2026, 12, 26)]])
    s = openpyxl.load_workbook(tmp_path / "s.xlsx").active
    assert [c.value for c in s["B"]] == ["سعر", 1.5, datetime(2026, 12, 26)] and s.sheet_view.rightToLeft and s["A1"].font.b


def test_change_cells_and_keep_the_rest(tmp_path):
    cells = '<row r="1" spans="1:2"><c r="A1" s="3" t="inlineStr"><is><t>price</t></is></c><c r="B1" s="4"><v>5</v></c></row><row r="2"><c r="A2" s="2"><v>7</v></c><c r="B2" s="5"><f>A2*2</f><v>14</v></c></row>'
    file = workbook(tmp_path / "e.xlsx", [("S", cells, ""), ("T", '<row r="1"><c r="A1"><f>S!A2</f><v>7</v></c></row>', "")])
    assert F.edit_excel(file, str(tmp_path / "f.xlsx"), {(2, 0): Decimal("8.5")}, {1: "new", 2: 3}) is True
    with zipfile.ZipFile(tmp_path / "f.xlsx") as z:
        first, second = z.read("xl/worksheets/s1.xml").decode(), z.read("xl/worksheets/s2.xml").decode()
    assert '<c r="A2" s="2"><v>8.5</v></c>' in first and '<c r="B2" s="5"><f>A2*2</f></c>' in first and '<c r="C2"><v>3</v></c>' in first and ">new<" in first and "spans" not in first
    assert "<f>S!A2</f></c>" in second, "old results must go, so that the program works them out again"
    assert F.edit_excel(file, str(tmp_path / "f.csv"), {}) is False


ODS = ('<office:document-content xmlns:office="o" xmlns:table="t" xmlns:text="x"><office:body><office:spreadsheet><table:table table:name="Eins">'
       '<table:table-row><table:table-cell office:value-type="string"><text:p>Datum</text:p></table:table-cell><table:table-cell office:value-type="string" table:number-columns-repeated="2"><text:p>Wert</text:p></table:table-cell></table:table-row>'
       '<table:table-row table:number-rows-repeated="2"><table:table-cell/></table:table-row>'
       '<table:table-row><table:table-cell office:value-type="date" office:date-value="2026-12-26"><text:p>26.12.26</text:p></table:table-cell><table:table-cell office:value-type="float" office:value="1234.5"><text:p>1.234,50</text:p></table:table-cell>'
       '<table:table-cell office:value-type="percentage" office:value="0.19"><text:p>19 %</text:p></table:table-cell><table:table-cell table:number-columns-repeated="1000"/></table:table-row>'
       "</table:table></office:spreadsheet></office:body></office:document-content>")


def test_opendocument(tmp_path):
    file = pack(tmp_path / "a.ods", {"mimetype": "application/vnd.oasis.opendocument.spreadsheet", "content.xml": ODS})
    assert [(n, r[:3]) for n, r in F.rows(file)] == [(1, ["Datum", "Wert", "Wert"]), (4, ["2026-12-26", "1234.5", "19%"])]
    text = ODS[:ODS.index("<office:spreadsheet>")] + '<text:h>Titel</text:h><text:p>eins<text:s/>zwei<text:tab/>drei <text:span>vier</text:span></text:p></office:body></office:document-content>'
    assert F.read(pack(tmp_path / "a.odt", {"mimetype": "application/vnd.oasis.opendocument.text", "content.xml": text})) == "Titel\neins zwei\tdrei vier\n"


W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def word(path, body, **more):
    return pack(path, {"word/document.xml": f"<w:document {W}><w:body>{body}</w:body></w:document>", **{f"word/{k}.xml": f"<w:x {W}>{v}</w:x>" for k, v in more.items()}})


def test_word(tmp_path):
    p = lambda *runs: "<w:p>" + "".join(f"<w:r><w:rPr><w:b/></w:rPr><w:t>{t}</w:t></w:r>" for t in runs) + "</w:p>"
    body = p("Dear ", "Ana &amp; Ben") + "<w:tbl><w:tr><w:tc>" + p("name") + "</w:tc><w:tc>" + p("amount") + "</w:tc></w:tr><w:tr><w:tc>" + p("Tea") + "</w:tc><w:tc>" + p("5") + "</w:tc></w:tr></w:tbl>"
    file = word(tmp_path / "a.docx", body, header1=p("Top"), footnotes=p("Note"))
    assert F.read(file) == "Top\nDear Ana & Ben\nname\namount\nTea\n5\nNote\n" and F.read(file, notes_last=False).splitlines()[1] == "Note"
    assert [(n, r) for n, r in F.table(file)] == [(2, {"name": "Tea", "amount": "5"})]


def test_change_words_and_keep_the_form(tmp_path):
    run = lambda t, form: f"<w:r><w:rPr><w:{form}/></w:rPr><w:t>{t}</w:t></w:r>"
    file = word(tmp_path / "a.docx", "<w:p>" + run("one , t", "b") + run("wo", "i") + "<w:r><w:tab/></w:r>" + run(" , three  &lt;", "u") + "</w:p><w:p>" + run("same", "b") + "</w:p>")
    assert F.edit_word(file, str(tmp_path / "b.docx"), lambda t: t.replace(" ,", ",").replace("  ", " ").replace("two", "TWO")) == 1
    with zipfile.ZipFile(tmp_path / "b.docx") as z:
        xml = z.read("word/document.xml").decode()
    assert re.findall(r"<w:(b|i|u)/></w:rPr><w:t[^>]*>([^<]*)<", xml) == [("b", "one, T"), ("i", "WO"), ("u", ", three &lt;"), ("b", "same")]


def test_pages_and_books(tmp_path):
    page = "<!DOCTYPE html><html><head><title>t</title><style>p{}</style></head><body><h1>Rice &amp; beans</h1><p>Two <b>cups</b><br>of water</p><script>x()</script><ruby>米<rt>こめ</rt></ruby></body></html>"
    (tmp_path / "a.html").write_text(page, encoding="utf-8")
    assert F.read(str(tmp_path / "a.html")) == "Rice & beans\n\nTwo cups\nof water\n\n米\n"
    (tmp_path / "t.xls").write_text("<html><table><tr><th>id</th><th>name</th></tr><tr><td>1</td><td>A &amp; B</td></tr></table></html>", encoding="utf-8")
    assert F.table(str(tmp_path / "t.xls")) == [(2, {"id": "1", "name": "A & B"})]
    chapter = "<html><body><p>{}</p></body></html>"
    book = pack(tmp_path / "b.epub", {"META-INF/container.xml": '<c xmlns="x"><rootfile full-path="O/c.opf"/></c>', "O/a b.xhtml": chapter.format("second"), "O/1.xhtml": chapter.format("first"),
                                      "O/c.opf": '<p xmlns="x"><item id="a" href="a%20b.xhtml"/><item id="b" href="1.xhtml"/><itemref idref="b"/><itemref idref="a"/></p>'})
    assert F.read(book).split() == ["first", "second"]


@pytest.mark.parametrize("text, columns, line", [
    ("a;b\n1,5;x\n", ["a", "b"], 2), ("Report 2026\n\na,b\n1,2\n", ["a", "b"], 4), ("sep=;\na;b\n1;2\n", ["a", "b"], 3), ("name;price\nTea;₹1,25,000\nCup;₹2,50,000\n", ["name", "price"], 2),
    ("\ufeffa\tb\n1\t2\n", ["a", "b"], 2), ("a,a,\n1,2,3\n", ["a", "a (2)", "column 3"], 2), ('a,b\n"x\ny",2\n', ["a", "b"], 2)])
def test_tables_from_everywhere(tmp_path, text, columns, line):
    (tmp_path / "t.csv").write_text(text, encoding="utf-8")
    t = F.table(str(tmp_path / "t.csv"))
    assert t.columns == columns and t[0][0] == line and len(t[0][1]) == len(columns)


def test_other_column_names(tmp_path):
    (tmp_path / "t.csv").write_text("Umsatz\n;;\nDatum;Artikel-Name;Menge\n1.2.2026;Tee;5\n", encoding="cp1252")
    t = F.fields(str(tmp_path / "t.csv"), ("date", "product"), "date=Datum, product=Artikel-Name")
    assert t == [(4, {"date": "1.2.2026", "product": "Tee", "menge": "5"})] and t.heads == ["Datum", "Artikel-Name", "Menge"]
    for given, said in (("", "needs the columns date, product. It has: "), ("date=Tag, product=Menge", "has no column Tag")):
        with pytest.raises(SystemExit, match=said):
            F.fields(str(tmp_path / "t.csv"), ("date", "product"), given)


@pytest.mark.parametrize("raw, said", [(b"\xff\xd8\xff\xe0", "is a picture"), (b"PK\x03\x04rest", "is damaged"), (b"", "holds no table")])
def test_files_that_cannot_be_read_say_why(tmp_path, raw, said):
    (tmp_path / "f.csv").write_bytes(raw)
    with pytest.raises(SystemExit, match=said):
        F.table(str(tmp_path / "f.csv"))
    with pytest.raises(SystemExit, match="there is no file"):
        F.table(str(tmp_path / "gone.csv"))


def test_clock_times():
    for text, minutes in (("18:30", 1110), ("18.30", 1110), ("18h30", 1110), ("1830", 1110), ("6:30 PM", 1110), ("6pm", 1080), ("٦:٣٠ م", 1110), ("下午6:30", 1110), ("午後6時30分", 1110), ("오후 6시 30분", 1110), ("12 am", 0), ("12:15 a.m.", 15), ("12:05 pm", 725),
                          ("24:00", 1440), ("25:00", None), ("8:75", None), ("", None), ("abc", None), ("08:30:00", 510), ("9 Uhr", 540), ("8:00 ص", 480), ("13:00 PM", 780)):
        assert N.clock(text) == minutes, text
    for text, day, hour in (("31/12/2027 18:30", "31/12/2027", "18:30"), ("2027-01-05T18:30:00", "2027-01-05", "18:30:00"), ("5 Jan 2027, 6:30 PM", "5 Jan 2027", "6:30 PM"), ("2027年1月5日 下午6:30", "2027年1月5日", "下午6:30"), ("05.01.2027", "05.01.2027", ""), ("18:30", "", "18:30")):
        assert N.apart(text) == (day, hour), text


def test_day_and_month():
    assert N.dates(["06.01.2027"]) == ([date(2027, 1, 6)], False)
    assert N.dates(["06/01/2027"])[1] is True and N.dates(["06/01/2027"], True) == ([date(2027, 6, 1)], False)
    assert N.dates(["06/01/2027", "17/01/2027"]) == ([date(2027, 1, 6), date(2027, 1, 17)], False)


def test_no_program_reads_tables_by_itself():
    """Every program that reads a table of the user goes through the shared files, so that Excel works everywhere."""
    for f in ROOT.glob("plugins/*/skills/*/scripts/*.py"):
        text = f.read_text(encoding="utf-8")
        if f.name not in ("files.py", "csv_doctor.py", "bug.py"):  # bug.py cuts the raw text of a file that makes a program fail
            assert "csv.DictReader" not in text and "csv.reader" not in text, f
    assert list(csv.reader(io.StringIO("a,b")))  # the module itself is fine
