"""Reads the files people have and writes files they can open. Every skill that needs it has a copy beside its program.

  read(path)        the text of a text file in any encoding, of Word (.docx), OpenDocument text (.odt), an e-book (.epub), a web page and, where a reader is installed, PDF
  rows(path)        the rows of a table as (line, [cells]): CSV in any encoding, Excel (.xlsx), OpenDocument (.ods), a table in Word or on a web page
  table(path)       the same as (line, {column: cell}), with the names in .columns, and without the title lines above the header
  fields(path, need)  the same with the column names a program knows, such as paid_by, and an error that helps when one is missing
  save(path, rows)  Excel (.xlsx) or CSV that Excel opens with the right letters
  edit_excel, edit_word   a copy of a file with some words or cells changed and its colors, fonts and pictures kept
"""
import csv
import io
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import zipfile
from collections import Counter
from datetime import date, datetime, timedelta
from decimal import Decimal
from difflib import SequenceMatcher
from html import unescape
from html.parser import HTMLParser
from urllib.parse import unquote
from xml.etree import ElementTree
from xml.sax.saxutils import escape

csv.field_size_limit(10 ** 9)
for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, "reconfigure"):
        stream.reconfigure(encoding="utf-8")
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


class Table(list):
    """Rows. columns: their names. heads: the names as the file writes them. top: the line of the header. mark: what separates the cells in a CSV file, or ''."""
    columns, heads, top, mark = (), (), 1, ""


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
    """(text, encoding, [(encoding, first line with special letters) of other readings])"""
    clean = lambda t: t.replace("\0", "")  # damaged files; older versions of Python stop at this sign
    if encoding or raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        try:
            return clean(raw.decode(encoding or "utf-16")), encoding or "utf-16", []
        except (UnicodeDecodeError, LookupError):
            sys.exit(f"error: the file cannot be read as {encoding or 'utf-16'}")
    try:
        return clean(raw.decode("utf-8-sig")), "utf-8", []
    except UnicodeDecodeError:
        found = guesses(raw) or [(0, "cp1252", raw.decode("cp1252", errors="replace"))]
        show = lambda t: next((x.strip()[:70] for x in t.splitlines() if not x.isascii()), "")
        return clean(found[0][2]), found[0][1], [(e, show(t)) for _, e, t in found[:5]]


def note(text):
    print(f"note: {text}", file=sys.stderr)


def load(path):
    """(kind, content, name of a sheet or ''). The kind is xlsx, xls, ods, docx, odt, epub, pdf or text."""
    sheet = ""
    if not os.path.exists(path) and "#" in path and os.path.exists(path.rpartition("#")[0]):  # book.xlsx#Prices
        path, _, sheet = path.rpartition("#")
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except FileNotFoundError:
        sys.exit(f"error: there is no file {path}")
    except (IsADirectoryError, PermissionError):
        sys.exit(f"error: {path} is a folder or cannot be opened")
    if raw[:4] == b"PK\x03\x04":
        try:
            z = zipfile.ZipFile(io.BytesIO(raw))
        except zipfile.BadZipFile:
            sys.exit(f"error: {path} is damaged. Open it, save it again and repeat")
        if sum(i.file_size for i in z.infolist()) > 400_000_000:
            sys.exit(f"error: {path} is too large when it is unpacked")
        inside = set(z.namelist())
        for kind, part in (("xlsx", "xl/workbook.xml"), ("docx", "word/document.xml")):
            if part in inside:
                return kind, z, sheet
        if "META-INF/container.xml" in inside:
            return "epub", z, sheet
        if "content.xml" in inside:
            return "ods" if b"spreadsheet" in z.read("mimetype") else "odt", z, sheet
        sys.exit(f"error: {path} is " + ("a Numbers file: choose File, Export To, Excel in Numbers" if any(x.endswith(".iwa") for x in inside) else "a packed file: unpack it first"))
    if raw[:4] == b"\xd0\xcf\x11\xe0":
        return "xls", raw, sheet
    if raw[:4] == b"%PDF":
        return "pdf", path, sheet
    if raw[:3] == b"\xff\xd8\xff" or raw[:4] == b"\x89PNG" or raw[4:8] == b"ftyp":
        sys.exit(f"error: {path} is a picture or a film. Type what it shows into a file first")
    return "text", raw, sheet


def clean(text):
    return re.sub(r"[ \t\u00a0\u202f]+", " ", text or "").strip()


def style_of(code):
    """How Excel shows a number with this format: date, clock, both, hours, percent, a number of digits, or ''."""
    if re.search(r"\[[hms]+\]", code, re.I):
        return "hours"
    code = re.sub(r'"[^"]*"|\\.|\[[^\]]*\]|_.|\*.', "", code.split(";")[0]).lower()
    if "general" in code or re.search(r"[0#?]\s*e[+-]", code) or not re.search("[a-z%0]", code):
        return ""
    clock = bool(re.search("[hs]|am/pm", code))
    day = bool(re.search("[dy]", code)) or "m" in code and not clock
    if day or clock:
        return "both" if day and clock else "date" if day else "clock"
    return "percent" if "%" in code else len(code) if re.fullmatch("0{2,}", code) else ""


def plain(text):
    """A number of Excel as digits with a decimal point. 1.234 gets a zero more, because 1.234 alone can also mean 1234."""
    x = float(text)
    if x == int(x) and abs(x) < 1e15:
        return str(int(x))
    s = format(Decimal(f"{x:.15g}"), "f")
    return s + "0" if re.fullmatch(r"-?\d{1,3}\.\d{3}", s) else s


def shown(text, style, start):
    """The cell as a person sees it, with dates as 2026-12-31 and times as 14:30."""
    x = float(text)
    if style == "percent":
        return plain(repr(round(x * 100, 10))) + "%"
    if isinstance(style, int):
        return ("-" if x < 0 else "") + f"{abs(round(x)):0{style}}"
    if style == "" or x < 0 or x > 2958465:
        return plain(text)
    seconds = round(x * 86400)
    if style == "hours":
        return f"{seconds // 3600}:{seconds // 60 % 60:02}" + (f":{seconds % 60:02}" if seconds % 60 else "")
    when = start + timedelta(seconds=seconds + 86400 * (start.year == 1899 and x < 60))
    clock = f"{when:%H:%M}" + (f":{when:%S}" if when.second else "")
    return clock if style == "clock" or x < 1 else f"{when:%Y-%m-%d}" + (f" {clock}" if style == "both" and clock != "00:00" else "")


def said(e):
    """The text of an Excel string. rPh, the reading of kanji, is left out."""
    return "".join(t.text or "" for part in ([e] if e.tag.endswith("}t") else e) if not part.tag.endswith("}rPh") for t in part.iter() if t.tag.endswith("}t"))


class Book:
    """What is needed to read the cells of an Excel file."""

    def __init__(self, z):
        tree = lambda name: ElementTree.fromstring(z.read(name))
        book, inside = tree("xl/workbook.xml"), set(z.namelist())
        files = {r.get("Id"): r.get("Target") for r in tree("xl/_rels/workbook.xml.rels")}
        place = lambda target: target.lstrip("/") if target.startswith("/") else "xl/" + target
        sheets = [(s.get("name"), place(files[next(v for k, v in s.attrib.items() if k.endswith("}id"))]), s.get("state") or "visible") for s in book.iter() if s.tag.endswith("}sheet")]
        self.sheets = sorted((s for s in sheets if s[1] in inside and "/worksheets/" in s[1]), key=lambda s: s[2] != "visible")
        self.start = datetime(1904, 1, 1) if any(p.get("date1904") in ("1", "true") for p in book.iter() if p.tag.endswith("}workbookPr")) else datetime(1899, 12, 30)
        self.texts = [said(e) for e in tree("xl/sharedStrings.xml")] if "xl/sharedStrings.xml" in inside else []
        self.styles = []
        if "xl/styles.xml" in inside:
            look = tree("xl/styles.xml")
            own = {f.get("numFmtId"): style_of(f.get("formatCode") or "") for f in look.iter() if f.tag.endswith("}numFmt")}
            known = {**{str(n): "date" for n in (*range(14, 18), *range(27, 32), 34, 35, 36, *range(50, 59))}, "9": "percent", "10": "percent", "18": "clock", "19": "clock", "20": "clock", "21": "clock", "22": "both", "32": "clock",
                     "33": "clock", "45": "hours", "46": "hours", "47": "hours", **own}
            self.styles = [known.get(x.get("numFmtId"), "") for group in look if group.tag.endswith("}cellXfs") for x in group]

    def pick(self, sheet):
        if sheet and sheet not in [s[0] for s in self.sheets]:
            sys.exit(f"error: there is no sheet {sheet}. Found: {', '.join(s[0] for s in self.sheets)}")
        return [s for s in self.sheets if not sheet or s[0] == sheet]

    def cell(self, c, seen):
        """(column, text) of a cell; seen: the number of cells before it. The text is None for a formula without a result."""
        letters = re.match("[A-Z]*", c.get("r") or "")[0]
        column = sum((ord(x) - 64) * 26 ** i for i, x in enumerate(reversed(letters))) - 1 if letters else seen
        kind, style = c.get("t") or "n", int(c.get("s") or 0)
        value = next((v.text or "" for v in c if v.tag.endswith("}v")), None)
        if kind == "inlineStr":
            text = "".join(said(v) for v in c if v.tag.endswith("}is"))
        elif not value:
            text = None if kind != "str" and any(v.tag.endswith("}f") for v in c) else ""
        elif kind == "s":
            text = self.texts[int(value)]
        elif kind == "n":
            text = shown(value, self.styles[style] if style < len(self.styles) else "", self.start)
        else:
            text = {"1": "TRUE", "0": "FALSE"}.get(value, value) if kind == "b" else re.sub(r"T00:00:00(\.0+)?Z?$", "", value) if kind == "d" else value
        return column, text and text.replace("\r\n", "\n").replace("_x000D_", "")


def excel(z, sheet):
    """The rows of one sheet as (line, [cells])."""
    book, out, taken, unknown = Book(z), [], "", 0
    for name, part, _ in book.pick(sheet):
        line = 0
        for row in ElementTree.fromstring(z.read(part)).iter():
            if not row.tag.endswith("}row"):
                continue
            line, cells = int(row.get("r") or line + 1), []
            for c in row:
                column, text = book.cell(c, len(cells))
                unknown += text is None
                cells += [""] * (column - len(cells)) + [text or ""]
            if any(x.strip() for x in cells):
                out.append((line, cells))
        if out:
            taken = name
            break
    if unknown:
        note(f"{unknown} cells hold formulas without a result. Open the file in Excel or LibreOffice, save it and repeat")
    others = [s[0] for s in book.sheets if s[0] != taken]
    if others and not sheet and taken:
        note(f"read the sheet {taken}. For another one write the file name, # and the sheet: {', '.join(others[:8])}")
    return out


def letters(column):
    return (letters(column // 26 - 1) if column >= 26 else "") + chr(65 + column % 26)


def cell_xml(at, value, style="", prefix=""):
    """One cell of a sheet. Numbers stay numbers."""
    look = f' s="{style}"' if style != "" else ""
    if isinstance(value, (int, float, Decimal)) and not isinstance(value, bool) and abs(value) < 1e15:
        return f'<{prefix}c r="{at}"{look}><{prefix}v>{value}</{prefix}v></{prefix}c>'
    text = escape(re.sub("[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]", "", str(value)))
    return f'<{prefix}c r="{at}"{look} t="inlineStr"><{prefix}is><{prefix}t xml:space="preserve">{text}</{prefix}t></{prefix}is></{prefix}c>' if text else ""


def edit_excel(source, target, change, more=None):
    """A copy of an Excel file in which some cells of the sheet that rows() reads have a new content. Everything else, such as colors, widths and other
    sheets, stays as it is. change: {(line, column from 0): value}. more: {line: value} for a new column at the end. False: this file cannot be edited."""
    kind, z, sheet = load(source)
    if kind != "xlsx" or not str(target).lower().endswith(".xlsx"):
        return False
    book = Book(z)
    for _, part, _ in book.pick(sheet):
        xml, seen, last, formulas = z.read(part).decode("utf-8"), set(), 0, 0
        for r in re.finditer(r'<(?:\w+:)?c r="([A-Z]+)\d+"', xml):
            last = max(last, sum((ord(x) - 64) * 26 ** i for i, x in enumerate(reversed(r[1]))))
        if not last:
            continue

        def row(m):
            nonlocal formulas
            prefix, line = m[2] or "", int(re.search(r'\br="(\d+)"', m[1])[1])

            def cell(c):
                nonlocal formulas
                at = re.search(r'\br="([A-Z]+)\d+"', c[1])
                column = sum((ord(x) - 64) * 26 ** i for i, x in enumerate(reversed(at[1]))) - 1
                if (line, column) not in change:
                    return c[0]
                seen.add((line, column))
                formulas += f"<{prefix}f" in c[0]
                return cell_xml(f"{at[1]}{line}", change[line, column], (re.search(r'\bs="(\d+)"', c[1]) or ["", ""])[1], prefix)
            inner = re.sub(r"<(?:\w+:)?c\b([^>]*?)(?:/>|>.*?</(?:\w+:)?c>)", cell, m[3], flags=re.S)
            extra = cell_xml(f"{letters(last)}{line}", more[line], "", prefix) if more and line in more else ""
            return re.sub(r' spans="[^"]*"', "", m[1]) + inner + extra + m[4]
        try:
            xml = re.sub(r"(<(\w+:)?row\b[^>]*[^/]>)(.*?)(</(?:\w+:)?row>)", row, xml, flags=re.S)
        except TypeError:  # rows or cells without a place of their own
            return False
        if seen != set(change) or formulas and 't="shared"' in xml:
            return False
        xml = re.sub(r"<(\w+:)?dimension\b[^>]*/>", "", xml)
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as new:
            for item in z.infolist():
                data = z.read(item)
                if item.filename == "xl/calcChain.xml":
                    continue
                if item.filename in ("[Content_Types].xml", "xl/_rels/workbook.xml.rels"):
                    data = re.sub(rb"<(?:Override|Relationship)\b[^>]*calcChain[^>]*/>", b"", data)
                if item.filename == "xl/workbook.xml":
                    data = re.sub(rb'(<(?:\w+:)?calcPr\b)(?![^>]*fullCalcOnLoad)', rb'\1 fullCalcOnLoad="1"', data)
                if item.filename == part:
                    data = xml.encode("utf-8")
                if item.filename.startswith("xl/worksheets/"):  # old results of formulas go, so that they are worked out again
                    data = re.sub(rb"(<(\w+:)?f\b[^>]*?(?:/>|>[^<]*</(?:\w+:)?f>))<(?:\w+:)?v>[^<]*</(?:\w+:)?v>", rb"\1", data)
                new.writestr(item.filename, data)
        if formulas:
            note(f"{formulas} of the changed cells held formulas and hold plain numbers now")
        return True
    return False


def old_excel(raw, sheet, path):
    """The rows of an .xls file. Needs the package xlrd."""
    try:
        import xlrd
    except ImportError:
        sys.exit(f"error: {path} is an old Excel or Word file. Open it and save it as .xlsx or .docx, or run: pip install xlrd")
    try:
        book = xlrd.open_workbook(file_contents=raw, formatting_info=True)
    except xlrd.XLRDError:
        sys.exit(f"error: {path} has a password or is an old Word file. Open it and save it as .xlsx or .docx without a password")
    if sheet and sheet not in book.sheet_names():
        sys.exit(f"error: there is no sheet {sheet}. Found: {', '.join(book.sheet_names())}")
    start = datetime(1904, 1, 1) if book.datemode else datetime(1899, 12, 30)
    for s in [book.sheet_by_name(sheet)] if sheet else sorted(book.sheets(), key=lambda s: s.visibility > 0):
        out = []
        for y in range(s.nrows):
            cells = []
            for c in s.row(y):
                look = style_of(book.format_map[book.xf_list[c.xf_index].format_key].format_str) if c.ctype in (2, 3) else ""
                cells.append(shown(repr(c.value), look, start) if c.ctype in (2, 3) else ["FALSE", "TRUE"][c.value] if c.ctype == 4 else xlrd.error_text_from_code.get(c.value, "") if c.ctype == 5 else str(c.value))
            if any(x.strip() for x in cells):
                out.append((y + 1, cells))
        if out:
            others = [n for n in book.sheet_names() if n != s.name]
            if others and not sheet:
                note(f"read the sheet {s.name}. For another one write the file name, # and the sheet: {', '.join(others[:8])}")
            return out
    return []


def pdf(path):
    """The text of a PDF, with pdftotext or pypdf."""
    text = None
    if shutil.which("pdftotext"):
        done = subprocess.run(["pdftotext", "-enc", "UTF-8", path, "-"], capture_output=True)
        text = done.stdout.decode("utf-8", "replace") if done.returncode == 0 else None
    if text is None:
        try:
            import pypdf
            text = "\n".join(p.extract_text() for p in pypdf.PdfReader(path).pages)
        except ImportError:
            sys.exit(f"error: {path} is a PDF. Take its text out first and save it as .txt, or run: pip install pypdf")
        except Exception:
            sys.exit(f"error: {path} cannot be opened. It is damaged or has a password")
    if len(text.split()) < 5:
        sys.exit(f"error: {path} holds pictures of pages and no text. Read them with text recognition (OCR) and save the text")
    text = re.sub("[\u202a-\u202e\u2066-\u2069]", "", text.replace("\x0c", "\n"))
    return re.sub("[\ufb50-\ufdff\ufe70-\ufefc]+", lambda m: unicodedata.normalize("NFKC", m[0]), text)  # Arabic letters saved as shapes


def opendocument(z, sheet):
    """The rows of one sheet of an .ods file."""
    tables = [t for t in ElementTree.fromstring(z.read("content.xml")).iter() if t.tag.endswith("}table")]
    get = lambda e, name: next((v for k, v in e.attrib.items() if k.endswith("}" + name)), None)
    if sheet and sheet not in [get(t, "name") for t in tables]:
        sys.exit(f"error: there is no sheet {sheet}. Found: {', '.join(get(t, 'name') for t in tables)}")
    for t in tables:
        if sheet and get(t, "name") != sheet:
            continue
        out, line = [], 0
        for row in (r for r in t.iter() if r.tag.endswith("}table-row")):
            cells = []
            for c in row:
                if not c.tag.endswith(("}table-cell", "}covered-table-cell")):
                    continue
                kind, value, text = get(c, "value-type"), get(c, "value"), "\n".join("".join(p.itertext()) for p in c if p.tag.endswith("}p"))
                if kind in ("float", "currency") and value:
                    text = text if re.fullmatch(r"0\d+", text) else plain(value)
                elif kind == "percentage" and value:
                    text = shown(value, "percent", None)
                elif kind == "date":
                    text = re.sub(r"T00:00:00$", "", get(c, "date-value") or "").replace("T", " ")
                    text = re.sub(r"(\d\d:\d\d):00$", r"\1", text)
                elif kind == "time":
                    h, m, s = re.match(r"PT(\d+)H(\d+)M(\d+)", get(c, "time-value") or "PT0H0M0S").groups()
                    text = f"{int(h):02}:{m}" + (f":{s}" if int(s) else "")
                cells += [text] * min(int(get(c, "number-columns-repeated") or 1), 2000 if text else 200)
            many = int(get(row, "number-rows-repeated") or 1)
            if any(x.strip() for x in cells):
                out += [(line + i + 1, cells[:]) for i in range(min(many, 100_000))]
            line += many
        if out:
            others = [get(x, "name") for x in tables if x is not t]
            if others and not sheet:
                note(f"read the sheet {get(t, 'name')}. For another one write the file name, # and the sheet: {', '.join(others[:8])}")
            return out
    return []


def said_in(p):
    """The text of a paragraph of an OpenDocument file."""
    out = p.text or ""
    for e in p:
        tag = e.tag.rpartition("}")[2]
        if tag == "s":
            out += " " * int(next(iter(e.attrib.values()), 1))
        elif tag not in ("note", "annotation"):
            out += {"tab": "\t", "line-break": "\n"}.get(tag) or said_in(e)
        out += e.tail or ""
    return out


def paragraphs(z, kind, notes_last=True):
    """The text of a Word or OpenDocument file, with headers, footnotes and tables. notes_last: footnotes after the text, not before it."""
    if kind == "odt":
        return "\n".join(said_in(p) for p in ElementTree.fromstring(z.read("content.xml")).iter() if p.tag.endswith(("}p", "}h"))) + "\n"
    out, order = [], ("header", "docume", "footno", "endnot", "footer") if notes_last else ("header", "footno", "endnot", "docume", "footer")
    for name in sorted((n for n in z.namelist() if re.fullmatch(r"word/(header\d*|document|footnotes|endnotes|footer\d*)\.xml", n)), key=lambda n: (order.index(n[5:11]), n)):
        xml = re.sub(r"<mc:Fallback\b.*?</mc:Fallback>|<w:moveFrom\b.*?</w:moveFrom>", "", z.read(name).decode("utf-8"), flags=re.S)  # what is there twice or was moved away
        for part in xml.split("</w:p>")[:-1]:
            words = re.findall(r"<w:(t)(?: [^>]*)?>([^<]*)</w:t>|<w:(tab|br|cr|noBreakHyphen)\b(?![^>]*w:pos)[^>]*/>", part)
            out.append("".join(unescape(text) if t else {"tab": "\t", "noBreakHyphen": "-"}.get(sign, "\n") for t, text, sign in words))
    return "\n".join(out).strip("\n") + "\n"


def change_paragraphs(xml, change):
    """The XML of a Word file with change(text) in place of the text of every paragraph. Every letter keeps the form of its place."""
    def paragraph(m):
        parts = [(p.start(2), p.end(2), unescape(p[2]), p[1]) if p[1] else (p.start(), p.start(), "\t" if "tab" in p[0] else "\n", None)
                 for p in re.finditer(r"(<w:t(?: [^>]*)?>)([^<]*)</w:t>|<w:(?:tab|br|cr)\b(?![^>]*w:pos)[^>]*/>", m[0])]
        old = "".join(p[2] for p in parts)
        new = change(old)
        if new == old:
            return m[0]
        steps, out, done, at = SequenceMatcher(None, old, new, autojunk=False).get_opcodes(), [], 0, 0
        last = max((i for i, p in enumerate(parts) if p[3]), default=0)
        for i, (start, end, text, tag) in enumerate(parts):
            stop, words = at + len(text), []
            for what, i1, i2, j1, j2 in steps:
                if i2 - i1 == j2 - j1:  # letter for letter
                    words.append(new[j1 + max(i1, at) - i1:j1 + max(min(i2, stop), max(i1, at)) - i1])
                elif at <= i1 < stop or i == last and i1 >= stop:  # new letters take the form of the place where they begin
                    words.append(new[j1:j2])
            at = stop
            if tag:
                text = escape("".join(words))
                tag = tag if "xml:space" in tag or text == text.strip() else tag[:-1] + ' xml:space="preserve">'
                out += [m[0][done:start - len(parts[i][3])], tag, text]
                done = end
        return "".join(out) + m[0][done:]
    return re.sub(r"<w:p[ >](?:(?!<w:p[ >]).)*?</w:p>", paragraph, xml, flags=re.S)


TEXTS = re.compile(r"word/(header\d*|document|footnotes|endnotes|footer\d*)\.xml")  # the parts of a Word file with text


def edit_word(source, target, change):
    """A copy of a Word file with change(text) in place of the text of every paragraph, also in headers and footnotes. Fonts, tables and pictures stay as
    they are. Gives back the number of changed paragraphs, or None when the source is no Word file."""
    kind, z, _ = load(source)
    if kind != "docx":
        return None
    changed = 0

    def counted(text):
        nonlocal changed
        new = change(text)
        changed += new != text
        return new
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as new_file:
        for item in z.infolist():
            data = z.read(item)
            new_file.writestr(item.filename, change_paragraphs(data.decode("utf-8"), counted).encode("utf-8") if TEXTS.fullmatch(item.filename) else data)
    return changed


class Words(HTMLParser):
    """The text of a web page as a person sees it."""

    def __init__(self, page):
        super().__init__()
        self.out, self.hidden = [], 0
        self.feed(page)

    def handle_starttag(self, tag, attrs):
        self.hidden += tag in ("script", "style", "title")
        if tag in ("br", "li", "tr", "dt", "dd"):
            self.out.append("\n")

    def handle_endtag(self, tag):
        self.hidden = max(0, self.hidden - (tag in ("script", "style", "title")))
        if tag in ("p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "section", "article", "table", "ul", "ol"):
            self.out.append("\n\n")
        elif tag in ("td", "th"):
            self.out.append("\t")

    def handle_data(self, data):
        if not self.hidden:
            self.out.append(re.sub(r"\s+", " ", data))


def page_text(page):
    text = "".join(Words(re.sub(r"<rt\b.*?</rt>|<rp\b.*?</rp>", "", page, flags=re.S | re.I)).out)  # the reading above kanji is no text of its own
    return re.sub(r"\n{3,}", "\n\n", re.sub(r"[ \t]*\n[ \t]*", "\n", text)).strip() + "\n"


def book(z):
    """The text of an e-book, chapter by chapter."""
    get = lambda name: ElementTree.fromstring(z.read(name))
    root = next(e.get("full-path") for e in get("META-INF/container.xml").iter() if e.tag.endswith("}rootfile"))
    tree, folder = get(root), root.rpartition("/")[0]
    items = {e.get("id"): e.get("href") for e in tree.iter() if e.tag.endswith("}item")}
    parts = [items.get(e.get("idref")) for e in tree.iter() if e.tag.endswith("}itemref")]
    names = [os.path.normpath(f"{folder}/{unquote(p.split('#')[0])}").replace(os.sep, "/").lstrip("/") for p in parts if p]
    if "META-INF/encryption.xml" in z.namelist() and b"xhtml" in z.read("META-INF/encryption.xml"):
        sys.exit("error: this e-book is locked by its shop and cannot be read here")
    return "\n\n".join(page_text(z.read(n).decode("utf-8", "replace")) for n in names if n in z.namelist())


def largest(tables):
    return max(tables, key=lambda t: sum(len(r) for r in t), default=[])


def word_table(z):
    """The largest table of a Word file."""
    tree, tables = ElementTree.fromstring(z.read("word/document.xml")), []
    for t in (t for t in tree.iter() if t.tag.endswith("}tbl")):
        tables.append([["\n".join("".join(x.text or "" for x in p.iter() if x.tag.endswith("}t")) for p in c.iter() if p.tag.endswith("}p")).strip() for c in r if c.tag.endswith("}tc")] for r in t if r.tag.endswith("}tr")])
    return list(enumerate(largest(tables), 1))


class Page(HTMLParser):
    """The tables of a web page. Some banks and shops give such a page the name .xls."""

    def __init__(self, text):
        super().__init__()
        self.tables, self.cell = [], None
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.tables.append([])
        elif tag == "tr" and self.tables:
            self.tables[-1].append([])
        elif tag in ("td", "th") and self.tables:
            self.tables[-1] or self.tables[-1].append([])
            self.cell = [""]
            self.tables[-1][-1].append(self.cell)
        elif tag == "br" and self.cell:
            self.cell[0] += "\n"

    def handle_endtag(self, tag):
        if tag in ("td", "th", "tr", "table"):
            self.cell = None

    def handle_data(self, data):
        if self.cell:
            self.cell[0] += data


def excel_2003(text):
    """The first sheet of an Excel file in the form of one XML text."""
    out, line = [], 0
    place = lambda e: next((int(v) for k, v in e.attrib.items() if k.endswith("}Index")), 0)
    for sheet in (e for e in ElementTree.fromstring(re.sub(r"^\s*<\?xml[^>]*\?>", "", text)).iter() if e.tag.endswith("}Worksheet")):
        for row in (e for e in sheet.iter() if e.tag.endswith("}Row")):
            line, cells = place(row) or line + 1, []
            for c in (e for e in row if e.tag.endswith("}Cell")):
                data = next((d for d in c if d.tag.endswith("}Data")), None)
                kind = next((v for k, v in data.attrib.items() if k.endswith("}Type")), "") if data is not None else ""
                value = "".join(data.itertext()) if data is not None else ""
                value = plain(value) if kind == "Number" else re.sub(r"T00:00:00(\.0+)?$|(:00)?\.0+$", "", value).replace("T", " ") if kind == "DateTime" else value
                cells += [""] * ((place(c) or len(cells) + 1) - 1 - len(cells)) + [value]
            if any(x.strip() for x in cells):
                out.append((line, cells))
        if out:
            break
    return out


def separator(text):
    """The sign between the columns: the one that gives the most lines of the same length."""
    best, score = ",", -1
    for d in ",;\t|":
        sizes = Counter(len(r) for r in csv.reader(io.StringIO(text[:200_000], newline=""), delimiter=d) if r)
        size, n = sizes.most_common(1)[0] if sizes else (1, 0)
        s = (n / max(sum(sizes.values()), 1)) ** 2 * min(size, 20) if size > 1 else 0
        if s > score:
            best, score = d, s
    return best


def is_utf8(raw):
    try:
        return raw.decode("utf-8-sig") is not None
    except UnicodeDecodeError:
        return raw[:2] in (b"\xff\xfe", b"\xfe\xff")


def text_of(raw, encoding):
    text, name, others = decode(raw, encoding)
    if others:
        note(f"the letters were read as {name}. If they look wrong, save the file as UTF-8")
    return text


def read(path, encoding=None, notes_last=True):
    """The text of a file. A table comes back as CSV."""
    kind, content, sheet = load(path)
    if kind in ("docx", "odt"):
        return paragraphs(content, kind, notes_last)
    if kind == "pdf":
        return pdf(path)
    if kind == "epub":
        return book(content)
    if kind == "text":
        text = text_of(content, encoding).replace("\r\n", "\n")
        return page_text(text) if re.match(r"\s*(<\?xml[^>]*>\s*)?(<!--.*?-->\s*)*<(!doctype html|html)", text, re.I | re.S) else text
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerows(cells for _, cells in rows(path))
    return out.getvalue()


def rows(path, encoding=None):
    """The rows of a table that hold something, as (line in the file, [cells])."""
    kind, content, sheet = load(path)
    if kind in ("xlsx", "ods", "xls"):
        return Table({"xlsx": excel, "ods": opendocument}[kind](content, sheet) if kind != "xls" else old_excel(content, sheet, path))
    if kind == "docx":
        return Table(word_table(content))
    if kind in ("odt", "epub"):
        sys.exit(f"error: {path} is a text document. Copy its table into a spreadsheet")
    if kind == "pdf":
        sys.exit(f"error: {path} is a PDF. Take its table out first, save it as .csv, and compare the number of lines and the sum with the PDF")
    text = text_of(content, encoding)
    if "urn:schemas-microsoft-com:office:spreadsheet" in text[:3000]:
        return Table(excel_2003(text))
    if re.match(r"\s*<", text) and "<table" in text.lower():
        found = largest([[[clean(c[0]) for c in r] for r in t] for t in Page(text).tables])
        return Table((n, r) for n, r in enumerate(found, 1) if any(r))
    first = re.match(r"sep=(.)\r?\n", text)  # a line that only Excel understands
    text = text[first.end():] if first else text
    out, line = Table(), 1 + bool(first)
    out.mark = first[1] if first else separator(text)
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=out.mark)
    for cells in reader:
        if any(c.strip() for c in cells):
            out.append((line, cells))
        line = reader.line_num + 1 + bool(first)
    return out


def table(path, encoding=None, need=()):
    """The rows as (line, {column: cell}). Lines above the header, such as a title, are left out. need: words that the header holds."""
    found = rows(path, encoding)
    if not found:
        sys.exit(f"error: {path} holds no table")
    full = [sum(bool(c.strip()) for c in cells) for _, cells in found]
    usual, key = Counter(full[:200]).most_common(1)[0][0], lambda c: re.sub(r"[\s_]+", "_", c.strip().casefold())
    named = [i for i, (_, cells) in enumerate(found[:60]) if {key(c) for c in cells} & {key(x) for x in need}]
    top = named[0] if named else next((i for i, n in enumerate(full) if n >= max(1, 0.6 * usual)), 0)
    if top:
        note(f"{top} line{'s' * (top > 1)} above the table left out: " + " / ".join(" ".join(filter(None, cells))[:40] for _, cells in found[:min(top, 3)]))
    out = Table()
    out.mark, out.top, out.columns = found.mark, found[top][0], []
    for i, name in enumerate(found[top][1], 1):
        name = unicodedata.normalize("NFC", name).strip().lstrip("\ufeff") or f"column {i}"
        out.columns.append(name if name not in out.columns else f"{name} ({i})")
    blank = [""] * len(out.columns)
    long = [n for n, cells in found[top + 1:] if any(c.strip() for c in cells[len(blank):])]
    if long:
        note(f"line {long[0]}{f' and {len(long) - 1} more' if len(long) > 1 else ''} has more cells than there are columns; the last cells were left out. A cell that holds the sign {out.mark or ','} must stand in quotes")
    out.extend((n, dict(zip(out.columns, [unicodedata.normalize("NFC", c).strip() for c in cells] + blank))) for n, cells in found[top + 1:])  # é is saved in two ways
    return out


def fields(path, need, columns="", encoding=None):
    """The rows as (line, {name: cell}), with small letters and _ in the names. columns: "date=Datum, product=Artikel" when the file uses other names."""
    key = lambda c: re.sub(r"[\s_-]+", "_", c.strip().casefold())
    given = {key(k): v.strip() for k, _, v in (part.partition("=") for part in re.split("[,;]", columns or "") if "=" in part)}
    found = table(path, encoding, need=(*need, *given.values()))
    wanted = {key(v): k for k, v in given.items()}
    names = {c: wanted.get(key(c), key(c)) for c in found.columns}
    unknown, lost = [v for v in given.values() if key(v) not in {key(c) for c in found.columns}], [n for n in need if n not in names.values()]
    if unknown or lost:
        sys.exit(f"error: {path} " + (f"has no column {unknown[0]}" if unknown else f"needs the column{'s' * (len(lost) > 1)} {', '.join(lost)}") + f". It has: {', '.join(found.columns)}"
                 + ("" if unknown else f'. If a column has another name, write for example --columns "{lost[0]}={found.columns[0]}"'))
    if not found:
        sys.exit(f"error: {path} has a header but no rows")
    out = Table((n, {names[c]: v for c, v in r.items()}) for n, r in found)
    out.columns, out.heads, out.top, out.mark = list(names.values()), found.columns, found.top, found.mark
    return out


def save(path, lines, sheet="Table", mark=","):
    """Writes rows. Numbers and dates become real numbers and dates in Excel, also a text such as 12.5, but not 007, 1.250 or a phone number.
    mark: what separates the cells of a CSV file."""
    lines = [list(r) for r in lines]
    if not str(path).lower().endswith(".xlsx"):
        with open(path, "w", encoding="utf-8-sig", newline="") as f:  # Excel needs the sign at the start to show the letters
            csv.writer(f, delimiter=mark or ",").writerows(lines)
        return
    wide = lambda s: max((sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in part) for part in str(s).split("\n")), default=0)
    right = Counter(unicodedata.bidirectional(c) in ("R", "AL") for r in lines for v in r if isinstance(v, str) for c in v if c.isalpha())
    body = []
    for y, r in enumerate(lines, 1):
        cells = []
        for x, v in enumerate(r):
            if isinstance(v, str) and y > 1 and re.fullmatch(r"-?(0|[1-9]\d{0,9})(\.\d{1,2}|\.\d{4,6})?", v):
                v = Decimal(v)
            if isinstance(v, (date, datetime)):
                days = (v if isinstance(v, datetime) else datetime(v.year, v.month, v.day)) - datetime(1899, 12, 30)
                cells.append(f'<c r="{letters(x)}{y}" s="{3 if isinstance(v, datetime) else 2}"><v>{days.days + days.seconds / 86400}</v></c>')
            elif v is not None:
                cells.append(cell_xml(f"{letters(x)}{y}", v, 1 if y == 1 and isinstance(v, str) else ""))
        body.append(f'<row r="{y}">{"".join(cells)}</row>')
    size = max((len(r) for r in lines), default=1) or 1
    widths = "".join(f'<col min="{i + 1}" max="{i + 1}" width="{min(60, max([wide(r[i]) for r in lines if len(r) > i] or [8]) + 3)}" customWidth="1"/>' for i in range(size))
    main, head = "http://schemas.openxmlformats.org/", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    kind, title = "application/vnd.openxmlformats-", escape(re.sub(r'[][:*?/"]', " ", sheet)[:31])
    parts = {
        "[Content_Types].xml": f'<Types xmlns="{main}package/2006/content-types"><Default Extension="rels" ContentType="{kind}package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
                               + "".join(f'<Override PartName="/xl/{p}.xml" ContentType="{kind}officedocument.spreadsheetml.{t}+xml"/>' for p, t in (("workbook", "sheet.main"), ("worksheets/sheet1", "worksheet"), ("styles", "styles"))) + "</Types>",
        "_rels/.rels": f'<Relationships xmlns="{main}package/2006/relationships"><Relationship Id="rId1" Type="{main}officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        "xl/workbook.xml": f'<workbook xmlns="{main}spreadsheetml/2006/main" xmlns:r="{main}officeDocument/2006/relationships"><sheets><sheet name="{title}" sheetId="1" r:id="rId1"/></sheets></workbook>',
        "xl/_rels/workbook.xml.rels": f'<Relationships xmlns="{main}package/2006/relationships">' + "".join(f'<Relationship Id="rId{i}" Type="{main}officeDocument/2006/relationships/{t}" Target="{p}"/>' for i, (t, p) in
                                                                                                           enumerate((("worksheet", "worksheets/sheet1.xml"), ("styles", "styles.xml")), 1)) + "</Relationships>",
        "xl/styles.xml": f'<styleSheet xmlns="{main}spreadsheetml/2006/main"><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/>'
                         '</fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/>'
                         '</cellStyleXfs><cellXfs count="4"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
                         '<xf numFmtId="14" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/><xf numFmtId="22" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>',
        "xl/worksheets/sheet1.xml": f'<worksheet xmlns="{main}spreadsheetml/2006/main"><sheetViews><sheetView{" rightToLeft=" + chr(34) + "1" + chr(34) if right[True] > right[False] else ""} workbookViewId="0">'
                                    f'<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><cols>{widths}</cols><sheetData>{"".join(body)}</sheetData></worksheet>'}
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for part, xml in parts.items():
            z.writestr(part, head + xml)
