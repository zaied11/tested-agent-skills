"""Every command written in a SKILL.md is run as it stands, on small sample files."""
import ast
import base64
import csv
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import zipfile
from datetime import date
from decimal import Decimal

import pytest
from conftest import ROOT, SKILLS, load

ALL = list(SKILLS.values())
JPEG = base64.b64decode(  # 1 x 1 pixel
    "/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////"
    "wgALCAABAAEBAREA/8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAgBAQABPxA=")

QR = base64.b64decode(  # https://example.com/menu
    "iVBORw0KGgoAAAANSUhEUgAAAGMAAABjAQAAAACnQIM4AAAA40lEQVR42tVUsQ0DIQy8DwVdsgASa9D9SrBAPiyQrETHGkgsAB3FKw6fKqnsMnGFpZPtO58BfUTBD2cNCGnfEhYqJ3zGdwbqtAeyPc8Hh0wmDISMIEBeteoypEcR1aR9IxMEcx7cswkC7jOeqPGtGdN9AI7aaviaudIocLhwyKfbF1I3p3jlR73DXFH4bWZz1jYmiUo25jmAfbBIDQ8sWeClTM1NSYtkm35VDeYi2FFzthOPfHt+us52SXetIlmJ5/1qAEsS5BRKU5Rch6v3VXSbW6LH4F03uftD/9oFev7BD/YCNE0AjDlB99QAAAAASUVORK5CYII=")


def docx(*paragraphs):
    """A Word file with these paragraphs."""
    xml = "".join(f"<w:p><w:r><w:t>{p}</w:t></w:r></w:p>" for p in paragraphs)
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("word/document.xml", f'<?xml version="1.0"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>{xml}</w:body></w:document>')
    return b.getvalue()


SRT = "1\n00:00:00,000 --> 00:00:03,000\nThe lighthouse was dark\n\n2\n00:01:10,000 --> 00:01:12,500\nThe lighthouse keeper went home\n"
API = {"openapi": "3.0.0", "info": {"title": "t", "version": "1"}, "paths": {"/items": {"get": {"responses": {"200": {"description": "ok"}}}}}}
SKILL_MD = '---\nname: helper\ndescription: "Checks files. Use when a file needs help."\n---\n\nLook at the file.\n'
CART = "def total(items):\n    return sum(items)\n"
CART_TEST = "import sys\nsys.path.insert(0, 'src')\nfrom cart import total\n\n\ndef test_total():\n    assert total([1, 2]) == 3\n"
PROJECT = {"PROJECT/src/cart.py": CART, "PROJECT/tests/test_cart.py": CART_TEST, "PROJECT/package.json": '{"scripts": {"test": "exit 0"}}', "PROJECT/CLAUDE.md": "Prices are in `src/cart.py`.\n", "PROJECT/docs/agents.md": "Run `npm test`.\n"}
SAMPLES = {
    "skill-safety-check": {"FOLDER_OR_ZIP/SKILL.md": SKILL_MD, "checked.json": '{"skills": {}}'},
    "skill-doctor": {"FOLDER_OR_ZIP/SKILL.md": SKILL_MD, "FOLDER_OR_ZIP/scripts/a.py": "print(1)\n"},
    "agent-notes-check": PROJECT, "change-check": PROJECT, "test-strength-check": PROJECT,
    "source-tracer": {"report.docx": docx("Sales were 3 million euros."), "report.md": "Sales were 3 million euros.\n", "answer.md": "Sales were 3 million euros.\n", "sources/a.txt": "Sales: 3,000,000 euros\n", "paper.pdf": "%PDF-1.4\n",
                      "table.csv": "name,sales\nA,3000000\n", "page.html": "<html><body><p>Sales: 3 million euros</p></body></html>"},
    "plan-interview": {"plan.md": "# Shop\n\n## Where? {#place}\n\n## What may the rent be? {#rent}\n- **After:** place\n"},
    "bug-shrinker": {"order.json": '{"items": [{"qty": 1}, {"qty": 0}]}', "app.py": "import json, sys\nfor i in json.load(open(sys.argv[1]))['items']:\n    1 / i['qty']\n", "package.json": '{"scripts": {"test": "exit 0"}}',
                     "items.txt": "tests/test_a.py\ntests/test_b.py\n", "tests/test_a.py": "def test_a():\n    pass\n", "tests/test_b.py": "def test_b():\n    raise KeyError\n", "tests/test_cart.py": CART_TEST, "src/cart.py": CART},
    "page-design-check": {"FILE_OR_FOLDER/page.html": "<html><body><img src='a.png'></body></html>"},
    "invoice-maker": {"items.csv": "description,qty,unit_price\nLogo,1,450.00\nCards,500,0.085\n", "me.txt": "Ana Silva\nLisboa\nNIF 123456789\n"},
    "list-matcher": {"members.csv": "name,fee\nAna Silva,50\nBen Meyer,50\n", "guests.csv": "name\nSILVA Ana\n", "statement.csv": "date,text,amount\n2027-01-05,Payment Ana Silva 2027,50\n"},
    "mail-merge": {"letter.docx": docx("{street}", "Dear {name},", "please pay {amount|1,234.50}."), "mail.txt": "Dear {name},\nplease pay {amount}.\n", "people.csv": "name,street,amount\nAna,Ring 7,1250.5\nBen,,7\n"},
    "spending-summary": {"statement.csv": "date,description,amount\n2026-11-03,LIDL 123,-20.50\n2026-12-03,NETFLIX.COM,-9.99\n", "rules.txt": "lidl = Food\nnetflix = Subscriptions\n"},
    "timesheet-calculator": {"times.csv": "date,start,end,break\n2027-01-05,08:30,17:00,30\n2027-01-06,22:00,06:00,\n"},
    "sms-length-check": {"message.txt": "Hi {name}, your order is ready\n", "customers.csv": "name,phone\nAna,1\nZoë,2\n"},
    "calendar-file-maker": {"events.csv": "title,start,duration,repeat,until,remind\nCourse,2027-01-05 18:30,90,weekly,2027-03-01,30\n"},
    "citation-checker": {"paper.docx": docx("Sleep helps memory (Smith, 2020).", "References", "Smith, J. (2020). Sleep. Journal, 1, 1-9.")},
    "color-contrast-fixer": {"pairs.csv": "name,text,background,kind\nnote,#8a8a8a,#ffffff,\nbody,#222222,#ffffff,\n", "style.css": "body{color:#222}.note{color:#999}\n"},
    "csv-compare": {"old.csv": "id,name,price\n1,Pen,2\n2,Cup,5\n", "new.csv": "id,name,price\n1,Pen,3\n3,Bag,9\n"},
    "csv-doctor": {"data.csv": "id;name;price\n1;Pen;2,5\n2;Cup\n"},
    "cv-job-match": {"cv.docx": docx("Shop assistant since 2020", "Excel, customer service"), "job.txt": "Requirements:\n- Excel\n- customer service\n- Photoshop\n"},
    "decision-matrix": {"matrix.csv": "criterion,weight,better,A,B\nprice,5,low,100,150\nquality,3,,6,9\n"},
    "doc-link-check": {"README.md": "# Start\n[there](docs/a.md) [here](#start)\n", "docs/a.md": "# A\n"},
    "duplicate-file-finder": {"FOLDER/a.txt": "same", "FOLDER/b.txt": "same", "COPIES/moved.csv": "was at,is now at\nx,y\n"},
    "env-file-check": {".env": "API_URL=http://localhost\n", ".env.example": "API_URL=\nPORT=3000\n", "app.js": "listen(process.env.PORT, process.env.API_URL)\n"},
    "flashcard-builder": {"cards.txt": "In which year did the first man walk on the moon? | 1969 | history\n"},
    "flutter-rtl-check": {"PROJECT/lib/main.dart": "final a = Padding(padding: EdgeInsets.only(left: 8));\n"},
    "arabic-plural-check": {"PATH/app_ar.arb": '{"files": "{n, plural, one{ملف} other{{n} ملفات}}"}'},
    "arabic-text-cleaner": {"text.txt": "مرحبا , كيف حالك ?\n", "letter.docx": docx("مرحبا , كيف حالك ?")},
    "hidden-character-scan": {"FILE_OR_FOLDER/a.py": "x = 1\u200b\n", "file.txt": "a\u200bb\n"},
    "iban-check": {"customers.csv": "name,iban\nA,DE89370400440532013000\nB,DE88370400440532013000\n"},
    "invoice-math-check": {"lines.csv": "description,qty,unit_price\nChair,2,50\nTable,1,100\n"},
    "log-summary": {"app.log": "2026-12-26 14:03:11 ERROR text of the message 17\n2026-12-26 14:04:11 INFO ok\n"},
    "migration-risk-check": {"migrations/1.sql": "ALTER TABLE users ADD COLUMN age int NOT NULL;\n"},
    "openapi-breaking-changes": {"old.json": json.dumps(API), "new.json": json.dumps({**API, "paths": {}})},
    "page-seo-check": {"page.html": "<html lang='en'><head><title>Tea</title></head><body><h1>Tea</h1><img src='a.png'></body></html>"},
    "photo-privacy-cleaner": {"photo.jpg": JPEG, "photos/a.jpg": JPEG},
    "price-list-updater": {"prices.csv": "name,price\nShoes,25000\nLaces,1000\n"},
    "print-size-check": {"photo.jpg": JPEG},
    "private-data-redactor": {"letter.txt": "Ana Silva (ana@example.com) wrote to Acme GmbH and 王小明.\n", "contract.docx": docx("Between Ana Silva and Acme GmbH"),
                              "names.txt": "Ana Silva\nAcme GmbH\n", "customers.csv": "name,phone\nAna,+49 30 1234567\n"},
    "qr-code-explainer": {"photo.png": QR},
    "quiz-page-builder": {"quiz.csv": "question,correct,wrong1,wrong2,explanation\n2 + 2?,4,3,5,Two pairs make four.\n"},
    "recipe-scaler": {"recipe.txt": "1 1/2 cups flour\n0,5 l Milch\nmezzo bicchiere d'olio\nМука: 200 г\n醤油 大さじ2\n"},
    "recurring-charges-finder": {"statement.csv": "date,description,amount\n" + "".join(f"2026-0{m}-05,Music App,-9.99\n" for m in range(1, 8))},
    "reorder-planner": {"sales.csv": "date,product,quantity\n" + "".join(f"2026-11-{d:02},Pen,3\n" for d in range(1, 31)), "stock.csv": "product,stock\nPen,10\n"},
    "shared-expenses-settler": {"expenses.csv": "paid_by,amount,for,note\nAna,90,,dinner\nBen,30,Ana;Ben,taxi\nMei,0.01,,\n"},
    "shift-planner": {"team.csv": "name,max_shifts,days_off,shifts\n" + "".join(f"{n},,,\n" for n in ("Ana", "Ben", "Mei", "Omar", "Priya"))},
    "study-planner": {"topics.csv": "topic,hours,difficulty\nAlgebra,4,3\nGeometry,3,1\n"},
    "subtitle-fixer": {"film.srt": SRT, "texts.es.txt": "1| El faro estaba oscuro\n2| El farero se fue a casa\n"},
    "vocabulary-miner": {"film.srt": SRT, "known.txt": "dark\n"},
    "video-size-planner": {},
    "workday-calculator": {"holidays.txt": "2027-01-06\n", "leave.csv": "name,start,end\nAna,2027-01-04,2027-01-08\n"},
    "youtube-chapters": {"video.srt": SRT, "chapters.txt": "0:00 Start\n2:15 Why the first try failed\n5:00 What worked\n"},
}


def excel(text, path):
    """The table of a CSV sample as an Excel file, with real numbers and dates."""
    def value(v):
        return date.fromisoformat(v) if re.fullmatch(r"\d{4}-\d\d-\d\d", v) else Decimal(v) if re.fullmatch(r"-?(0|[1-9]\d*)(\.\d+)?", v) else v
    load("shared/files.py").save(path, [[value(v) for v in row] for row in csv.reader(io.StringIO(text))])


def history(folder):
    """A git history: v1.2 on main, and a branch with one more commit in which the sum is wrong."""
    git = lambda *w: subprocess.run(["git", "-C", str(folder), "-c", "user.name=t", "-c", "user.email=t@example.com", *w], check=True, capture_output=True)
    git("init", "-q", "-b", "main")
    for step in (["add", "-A"], ["commit", "-qm", "a"], ["tag", "v1.2"], ["checkout", "-qb", "work"]):
        git(*step)
    (folder / "src" / "cart.py").write_text("def total(items):\n    return sum(items) + 1\n" if folder.name != "PROJECT" else CART + "\n\ndef first(items):\n    return items[0]\n", encoding="utf-8")
    git("commit", "-qam", "b")


def commands(skill):
    body = (skill / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[2]
    return [" ".join(m.split()) for m in re.findall(r"`(python scripts/[^`]*)`", body)]


CASES = [(s.name, c) for s in ALL for c in commands(s)]


@pytest.mark.parametrize("name, command", CASES, ids=[f"{n}: {c[15:60]}" for n, c in CASES])
def test_command_in_the_instructions(name, command, tmp_path):
    for file, text in SAMPLES.get(name, {}).items() if " new " not in command else ():
        f = tmp_path / file
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
        if file.endswith(".csv") and file[:-4] + ".xlsx" in command:
            excel(text, f.with_suffix(".xlsx"))
    if name in ("change-check", "test-strength-check"):
        history(tmp_path / "PROJECT")
    elif " first " in command:
        history(tmp_path)
    if "npm " in command and not shutil.which("npm"):
        pytest.skip("needs npm")
    if "talk.mp4" in command:
        if not shutil.which("ffmpeg"):
            pytest.skip("needs ffmpeg")
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=duration=2:size=320x240:rate=10", str(tmp_path / "talk.mp4")], check=True)
    if "--image" in command:
        pytest.importorskip("cv2")
    words = shlex.split(command)
    r = subprocess.run([sys.executable, str(SKILLS[name] / words[1]), *words[2:]], cwd=tmp_path, capture_output=True, text=True, encoding="utf-8", timeout=120,
                       env={**os.environ, "HOME": str(tmp_path), "USERPROFILE": str(tmp_path)})
    out = r.stdout + r.stderr
    assert r.returncode in (0, 1) and out.strip(), out
    if '"TEXT"' not in command:
        assert not re.search(r"^(usage|error):|Traceback", out, re.M), out


@pytest.mark.parametrize("skill", ALL, ids=lambda s: s.name)
def test_format(skill):
    front, body = (skill / "SKILL.md").read_text(encoding="utf-8").split("---\n", 2)[1:]
    name, description = re.fullmatch(r"name: ([a-z0-9-]{1,64})\ndescription: (\"[^\"\n]+\"|'[^'\n]+')\n", front).groups()
    assert name == skill.name and 80 <= len(description) <= 260 and not re.search("[<>\\\\]", description)
    assert commands(skill) and len(body.splitlines()) < 80
    for script in (skill / "scripts").glob("*.py"):
        code = script.read_text(encoding="utf-8")
        if (ROOT / "shared" / script.name).exists():
            continue
        assert code.startswith("#!/usr/bin/env python3\n") and script.name in body
        for option in set(re.findall(r"(?<![\w-])--[a-z][\w-]*", body)) - {"--help"}:
            assert option in code, f"{option} is in the instructions but not in {script.name}"
        used = {n.name for x in ast.walk(ast.parse(code)) if isinstance(x, ast.Import) for n in x.names} | {x.module for x in ast.walk(ast.parse(code)) if isinstance(x, ast.ImportFrom)}
        assert not used & {"requests", "urllib.request", "socket", "http.client", "httpx", "aiohttp", "ftplib", "smtplib"}, "the scripts work offline"
