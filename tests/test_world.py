"""The general skills have to work with the languages, numbers, dates, files and bank codes of every country, not only of one."""
import re
import unicodedata
from importlib import resources
from pathlib import Path

import pytest
from conftest import ROOT, SKILLS, load as load_file
from test_everyday import load

GENERAL = {n: f for n, f in SKILLS.items() if f.parts[-3] != "arabic"}


def test_instructions_speak_to_everybody():
    """50 skills for everyone, 5 for Arabic. A general skill is described in plain English, so that it is found from any language."""
    assert len(GENERAL) == 50 and len(SKILLS) == 55
    for name, folder in GENERAL.items():
        description = (folder / "SKILL.md").read_text(encoding="utf-8").split("\n")[2]
        assert all(ord(c) < 0x250 for c in description), name


def test_shared_files_are_copied():
    """Each skill stands alone, so it has its own copy of what it needs from shared/. A repair must reach all copies: python3 make_zips.py"""
    m = load_file("make_zips.py")
    wanted = m.copies()
    assert len(wanted) > 30
    for copy, original in wanted.items():
        assert copy.exists() and copy.read_bytes() == original.read_bytes(), f"{copy} is old. Run: python3 make_zips.py"
    here = {f for f in ROOT.glob("plugins/*/skills/*/scripts/*.py") if (ROOT / "shared" / f.name).exists()}
    assert here == set(wanted), here - set(wanted)


@pytest.mark.parametrize("mark", ["NEW = {", "def outdated("])
def test_repeated_functions_are_the_same_everywhere(mark):
    found = {}
    for f in ROOT.glob("plugins/*/skills/*/scripts/*.py"):
        text = f.read_text(encoding="utf-8")
        if mark in text:
            found[f.name] = re.search(re.escape(mark) + r".*?(?=\n\n\n)", text, re.S)[0]
    assert len(found) >= 2 and len(set(found.values())) == 1, list(found)


@pytest.mark.parametrize("written, value", [
    ("1,250.50", "1,250.50"), ("Rs. 1,25,000.50", "125,000.50"), ("₹१,२५,०००.५०", "125,000.50"), ("１，２５０．５０", "1,250.50"), ("1'250.50", "1,250.50"),
    ("S/. 500", "500.00"), ("kr. 500", "500.00"), ("¥1,200", "1,200.00"), ("١٬٢٥٠٫٥", "1,250.50"), ("R$ 1.250,00", "1,250.00"), ("80.-", "80.00")])
def test_amounts(run, written, value):
    _, out = run("shared-expenses-settler/settle.py", "e.csv", ok=0, files={"e.csv": f'paid_by,amount,for\nAna,"{written}",\nBen,0,\n'})
    assert f"1 costs, {value} in total" in out or f"2 costs, {value} in total" in out, out


def test_amounts_that_must_not_be_guessed(run):
    for text in ("30k", "3万", "5 lakh", "1.2.3"):
        assert "error: line 2" in run("shared-expenses-settler/settle.py", "e.csv", ok=1, files={"e.csv": f"paid_by,amount,for\nAna,{text},\n"})[1]


def test_names_in_any_script(run):
    table = "paid_by；amount；for\n小明；90；小明；\n".replace("；", ",").replace("小明,\n", "小明；田中、José\n") + unicodedata.normalize("NFD", "José") + ",0,José\n"
    out = run("shared-expenses-settler/settle.py", "e.csv", ok=0, files={"e.csv": table})[1]
    assert "3 people" in out and "José pays 小明 30.00" in out and "田中 pays 小明 30.00" in out


def test_old_time_zone_data(run, monkeypatch):
    """Morocco, Cuba and a large part of Canada have new clock rules since 2026. A computer that does not know them must not be trusted silently."""
    from datetime import datetime, timedelta
    from zoneinfo import TZPATH
    m = load("cron-explainer/scripts/cron.py")
    today = {z: m.ZoneInfo(z) for z in m.NEW if "/" in z}
    if any(datetime(2027, 1, 15, tzinfo=z).utcoffset() != timedelta(hours=m.NEW[k]) for k, z in today.items()):
        pytest.skip("this computer itself has old time zone data")
    meeting = ("meeting-time-finder/find_time.py", "--date", "2027-01-18", "A=Casablanca", "B=London")
    events = {"e.csv": "title,start\nTea,2027-01-18 10:00\n"}
    assert "WARNING" not in run(*meeting, ok=0)[1] + run("calendar-file-maker/make_ics.py", "e.csv", "--tz", "America/Havana", ok=0, files=events)[1]
    for zone, twin in (("Africa/Casablanca", "Africa/Lagos"), ("America/Havana", "America/New_York"), ("Europe/London", "Europe/London")):  # zones with the old rules
        source = next((f for f in (Path(p) / twin for p in TZPATH) if f.exists()), None)
        data = source.read_bytes() if source else (resources.files("tzdata") / "zoneinfo" / twin).read_bytes()
        (run.dir / "old" / zone).parent.mkdir(parents=True, exist_ok=True)
        (run.dir / "old" / zone).write_bytes(data)
    monkeypatch.setenv("PYTHONTZPATH", str(run.dir / "old"))
    assert "older than the new clock rules of Africa/Casablanca" in run(*meeting)[1]
    assert "older than the new clock rules of America/Havana" in run("calendar-file-maker/make_ics.py", "e.csv", "--tz", "America/Havana", ok=0)[1]
    assert "older than the new clock rules of America/Havana" in run("cron-explainer/cron.py", "0 9 * * *", "--tz", "America/Havana", ok=0)[1]
    assert "WARNING" not in run("cron-explainer/cron.py", "0 9 * * *", "--tz", "Europe/London", ok=0)[1]


STATEMENTS = {  # country: (encoding, header, line with {m} for the month, monthly price)
    "India": ("utf-8", "Date,Narration,Withdrawal Amt.,Deposit Amt.", '17/{m:02}/26,NETFLIX COM,"1,049.00",', "1,049.00"),
    "Japan": ("cp932", "お取引日,お支払金額,お預り金額,お取引内容", '2026年{m}月17日,"1,490",,NETFLIX COM', "1,490.00"),
    "China": ("gb18030", "交易日期,摘要,支出,收入", "2026-{m:02}-17,NETFLIX COM,68.00,", "68.00"),
    "Russia": ("cp1251", "Дата операции;Описание;Сумма", "17.{m:02}.2026;NETFLIX COM;-1 099,00", "1,099.00"),
    "Brazil": ("cp1252", "Data;Histórico;Valor", "17/{m:02}/2026;NETFLIX COM;-39,90", "39.90"),
    "Poland": ("cp1250", "Data operacji;Opis operacji;Kwota", "2026-{m:02}-17;NETFLIX COM;-43,00 zł", "43.00"),
    "United Kingdom": ("utf-8", "Date,Description,Money Out,Money In", "17/{m:02}/2026,NETFLIX COM,£10.99,", "10.99"),
    "USA": ("utf-8", "Transaction Date,Description,Amount", "{m:02}/17/2026,NETFLIX COM,-15.49", "15.49"),
    "Indonesia": ("utf-8", "Tanggal,Keterangan,Debet,Kredit", '17/{m:02}/2026,NETFLIX COM,"186.000,00",', "186,000.00"),
    "Germany": ("cp1252", "Buchungstag;Verwendungszweck;Betrag", "17.{m:02}.26;NETFLIX COM;-13,99", "13.99"),
    "Egypt": ("utf-8", "التاريخ,البيان,مدين,دائن", "١٧/{m}/٢٠٢٦,NETFLIX COM,١٦٥٫٠٠,", "165.00"),
}


@pytest.mark.parametrize("country", STATEMENTS)
def test_bank_statements(run, country):
    code, head, line, price = STATEMENTS[country]
    text = "\r\n".join(["Account 1", "", head] + [line.format(m=m) for m in range(1, 10)])
    out = run("recurring-charges-finder/recurring.py", "s.csv", ok=0, files={"s.csv": text.encode(code)})[1]
    assert re.search(rf"netflix com \| monthly \| {re.escape(price)} \|.*\| 9 \| 2026-09-17", out, re.I), out


@pytest.mark.parametrize("before, change, after", [
    ("₹1,25,000", "+10%", "₹1,37,500"), ("1'250.50", "+10%", "1'375.55"), ("१२५०", "+10%", "१३७५"), ("1 250,00 Kč", "+10%", "1 375,00 Kč"), ("Rp 25.000", "+10%", "Rp 27.500"),
    ("٢٥٠٠", "+10%", "٢٧٥٠"), ("¥1,200", "-50%", "¥600")])
def test_prices_keep_their_style(run, before, change, after):
    run("price-list-updater/update_prices.py", "p.csv", "--change", change, "-o", "n.csv", files={"p.csv": f'name;price\nA;{before}\nB;{before}\n'})
    assert (run.dir / "n.csv").read_text(encoding="utf-8-sig").splitlines()[1].split(";")[1] == after


def test_invoice_with_two_taxes_and_rounded_cash_total(run):
    lines = {"i.csv": "description,qty,unit_price\nRice,3,33.35\n"}
    assert run("invoice-math-check/invoice_check.py", "i.csv", "--tax", "9+9", "--tax-amount", "18.00", "--total", "118.05", files=lines)[0] == 0
    code, out = run("invoice-math-check/invoice_check.py", "i.csv", "--tax", "9+9", "--total", "118", files=lines)
    assert "118.05" in out and "round" in out.lower()


@pytest.mark.parametrize("line, twice", [
    ("0,5 l Milch", "1 l Milch"), ("mezzo bicchiere d'olio", "1 bicchiere d'olio"), ("Мука: 200 г", "Мука: 400 г"), ("Яйца — 3 шт.", "Яйца — 6 шт."), ("醤油 大さじ2と1/2", "醤油 大さじ5"),
    ("牛奶250毫升", "牛奶500毫升"), ("소금 1/2작은술", "소금 1작은술"), ("नमक 1 चम्मच", "नमक 2 चम्मच"), ("Arroz: 2 xícaras", "Arroz: 4 xícaras"), ("Trứng 3 quả", "Trứng 6 quả"),
    ("نصف كوب سكر", "1 كوب سكر"), ("Mehl Type 405", "Mehl Type 405"), ("塩 少々", "塩 少々"), ("Время: 30 мин", "Время: 30 мин")])
def test_recipes(run, line, twice):
    assert run("recipe-scaler/scale.py", "r.txt", "--factor", 2, ok=0, files={"r.txt": line + "\n"})[1].splitlines()[2] == twice


@pytest.mark.parametrize("text, name, safe", [
    ("请联系王小明先生，电话138 0013 8000", "王小明", "请联系[NAME_1]先生，电话[PHONE_1]"), ("田中さん 090-1234-5678", "田中", "[NAME_1]さん [PHONE_1]"),
    ("Телефон: +7 912 345-67-89, Анна", "Анна", "Телефон: [PHONE_1], [NAME_1]"), ("SSN 536-22-1234 of Bob", "Bob", "SSN [ID_1] of [NAME_1]"),
    ("CPF 390.533.447-05, José", unicodedata.normalize("NFD", "José"), "CPF [ID_1], [NAME_1]"), ("आधार 2345 6789 0124 और रवि", "रवि", "आधार [ID_1] और [NAME_1]"),
    ("ذهب وعلي معه", "علي", "ذهب و[NAME_1] معه"), ("price 1.250.000 VND on 2026年12月26日", "x", "price 1.250.000 VND on 2026年12月26日")])
def test_private_data(run, text, name, safe):
    run("private-data-redactor/redact.py", "l.txt", "-o", "s.txt", "--name", name, ok=0, files={"l.txt": text})
    assert (run.dir / "s.txt").read_text(encoding="utf-8").strip() == safe


@pytest.mark.parametrize("lang, button, way", [("es", "Comprobar", "ltr"), ("he", "", "rtl"), ("zh-TW", "", "ltr"), ("hi", "", "ltr"), ("sw", "", "ltr"), ("ur", "", "rtl")])
def test_quiz_pages(run, lang, button, way):
    quiz = {"q.csv": "question,correct,wrong1,wrong2\n1+1?,2,3,4\n"}
    run("quiz-page-builder/build_quiz.py", "q.csv", "--lang", lang, ok=0, files=quiz)
    page = (run.dir / "quiz.html").read_text(encoding="utf-8")
    assert f'dir="{way}"' in page and button in page and ("Check" not in page or lang == "en")


def test_quiz_in_a_language_without_ready_buttons(run):
    quiz = {"q.csv": "question,correct,wrong1,wrong2\n1+1?,2,3,4\n"}
    assert "--words" in run("quiz-page-builder/build_quiz.py", "q.csv", "--lang", "cy", ok=1, files=quiz)[1]
    run("quiz-page-builder/build_quiz.py", "q.csv", "--lang", "cy", "--words", "Gwirio|Eto|yn gywir|Ateb cywir:|Atebwch bob cwestiwn yn gyntaf.", ok=0, files=quiz)
    assert "Gwirio" in (run.dir / "quiz.html").read_text(encoding="utf-8")


def test_cards_that_differ_only_in_vowel_signs(run):
    cards = "दिन | day\nदीन | poor\nكَتَبَ | he wrote\nكُتُب | books\nไม่ | not\nไหม้ | burnt\n"
    run("flashcard-builder/make_cards.py", "c.txt", "-o", "d.txt", files={"c.txt": cards})
    deck = (run.dir / "d.txt").read_text(encoding="utf-8")
    assert all(line.split(" | ")[0] in deck for line in cards.splitlines())


@pytest.mark.parametrize("text, word, common", [
    ("El faro estaba oscuro y el mar también. El farero encendió la luz del faro.", "faro", "el"), ("Старый маяк стоял на берегу, и маяк светил кораблям. Это был последний маяк.", "маяк", "на"),
    ("Der Leuchtturm war dunkel, und der Wärter ging zum Leuchtturm.", "Leuchtturm", "der"), ("समुद्र के किनारे एक पुराना प्रकाशस्तंभ था। प्रकाशस्तंभ की रोशनी दूर तक जाती थी।", "प्रकाशस्तंभ", "के")])
def test_words_worth_learning(run, text, word, common):
    out = run("vocabulary-miner/mine_words.py", "t.txt", ok=0, files={"t.txt": text})[1]
    found = [line.split(" | ")[0].strip() for line in out.splitlines() if " | " in line]
    assert word in found and common not in found, out


@pytest.mark.parametrize("body, missing", [
    ("Según García (2020) y (Peña, 2019).\n\nReferencias\n\nGarcía, J. (2020). El mar. Revista, 1, 1-9.\n", "Peña"),
    ("По данным (Иванов, 2020; Петрова, 2018).\n\nСписок литературы\n\nИванов И. И. Море. 2020.\n", "Петрова"),
    ("研究表明（王小明，2020；李华，2018）。\n\n参考文献\n\n王小明. 海洋研究[J]. 科学, 2020, 1: 1-9.\n", "李华"),
    ("كما ذكر (الجابري، 2020) و(العلي، 2018).\n\nالمراجع\n\nالجابري، محمد (2020). البحر. مجلة، 1، 1-9.\n", "العلي")])
def test_citations(run, body, missing):
    out = run("citation-checker/check_citations.py", "p.md", files={"p.md": body})[1]
    assert missing in out and not re.search(r"García|Иванов|王小明|الجابري", out), out


def test_cv_in_other_languages(run):
    files = {"cv.txt": "Vendedora desde 2020. Atención al cliente, inventario.", "ad.txt": "Requisitos:\n- atención al cliente\n- inventario\n- fotografía de producto\n"}
    out = run("cv-job-match/match.py", "cv.txt", "ad.txt", files=files)[1]
    missing = out.split("already")[0] if "already" in out else out
    assert "fotografía" in missing


def test_meeting_places(run):
    out = run("meeting-time-finder/find_time.py", "--date", "2027-03-24", "A=Mumbai", "B=Beijing:8-20", "C=Almaty:8-20", "D=Nairobi:7-19", ok=0)[1]
    assert all(z in out for z in ("Asia/Kolkata", "Asia/Shanghai", "Asia/Almaty", "Africa/Nairobi"))
    assert "several time zones" in run("meeting-time-finder/find_time.py", "--date", "2027-03-24", "A=Brazil", "B=Berlin", ok=1)[1]


@pytest.mark.parametrize("code, words", [("cp1251", "Имя;Город\nАнна;Москва\nПётр;Казань"), ("cp932", "名前;都市\n田中さくら;東京\n佐藤;さっぽろ市"), ("gb18030", "姓名;城市\n王小明;北京\n李华;上海"), ("cp1256", "الاسم;المدينة\nعلي;القاهرة\nسارة;الرباط"),
                                         ("cp874", "ชื่อ;เมือง\nสมชาย;กรุงเทพ\nมานี;เชียงใหม่"), ("cp1253", "Όνομα;Πόλη\nΓιώργος;Αθήνα\nΕλένη;Πάτρα"), ("cp949", "이름;도시\n김민수;서울\n이영희;부산")])
def test_old_encodings(run, code, words):
    run("csv-doctor/csv_doctor.py", "d.csv", "--fix", "c.csv", files={"d.csv": words.encode(code)})
    assert (run.dir / "c.csv").read_text(encoding="utf-8-sig").split() == words.replace(";", ",").split()


def test_tables_that_differ_only_in_writing(run):
    files = {"a.csv": "id;name;price\n1;" + unicodedata.normalize("NFC", "Café") + ";7,0\n", "b.csv": "id;name;price\n1;" + unicodedata.normalize("NFD", "Café") + ";7,00\n"}
    assert "0 changed" in run("csv-compare/csv_compare.py", "a.csv", "b.csv", "--key", "id", files=files)[1]


def test_subtitles(run):
    srt = "1\n00:00:01,000 --> 00:00:02,000\n{}\n"
    out = run("subtitle-fixer/fix_srt.py", "f.srt", files={"f.srt": srt.format("今天的天气真是太好了我们一起去公园吧")})[1]
    assert "characters a second" in out or "fast" in out, "18 signs in a second are too fast in Chinese"
    assert "0 problems" in run("subtitle-fixer/fix_srt.py", "f.srt", ok=0, files={"f.srt": srt.format("Guten Morgen, Anna")})[1]
    out = run("subtitle-fixer/fix_srt.py", "f.srt", "-o", "g.srt", files={"f.srt": srt.format("Привет, как дела?").encode("cp1251")})[1]
    assert "Привет" in (run.dir / "g.srt").read_text(encoding="utf-8")


def test_sizes(run):
    from test_docs import JPEG
    for size, ok in (("letter", True), ("jis-b5", True), ("35x45mm", True), ("2x2in", True), ("4x6", False)):
        out = run("print-size-check/print_size.py", "p.jpg", "--size", size, files={"p.jpg": JPEG})[1]
        assert ("error" in out) != ok, out
    for size in ("25 Mo", "1,5GB", "25MB"):
        assert "error:" not in run("video-size-planner/video_size.py", "--length", "12:30", "--target", size)[1]


def test_normal_characters_of_other_languages_are_left_alone(run):
    files = {"a/thai.txt": "ภาษา\u200bไทย\n", "a/japanese.txt": "東京\u3000大阪\n", "a/french.txt": "Où\u00a0? Là\u202f!\n", "a/persian.txt": "می\u200cروم\n", "a/hindi.txt": "क्\u200dष\n"}
    assert run("hidden-character-scan/scan_hidden.py", "a", files=files)[0] == 0
    out = run("hidden-character-scan/scan_hidden.py", "b.txt", ok=1, files={"b.txt": "p\u0430ypal\n"})[1]
    assert "DANGER" in out


def test_page_widths(run):
    page = '<html lang="ja"><head><title>{}</title><meta name="description" content="{}"></head><body><h1>x</h1><a href="/x">こちら</a></body></html>'
    out = run("page-seo-check/seo_check.py", "p.html", files={"p.html": page.format("東京のおいしいラーメン店を地元の人が紹介", "東京で本当においしいラーメン店を、地元に住む人が十軒えらんで紹介します。")})[1]
    assert "the title is" not in out and "the description is" not in out and "こちら" in out


@pytest.mark.parametrize("number, right", [
    ("021000021", True), ("021000022", False), ("032180000118359719", True), ("032180000118359718", False), ("2850590940090418135201", True), ("2850590940090418135202", False),
    ("HDFC0000001", True), ("DEUTDEFF500", True), ("DEUTZZFF", False), ("DE89 3704 0044 0532 0130 00", True), ("٠٢١٠٠٠٠٢١", True)])
def test_bank_numbers(number, right):
    assert (load("iban-check/scripts/iban.py").check(number)[1] == "") == right


def test_weekend_days_that_are_worked(run):
    args = ("workday-calculator/workdays.py", "between", "2027-02-01", "2027-02-28", "--holidays", "2027-02-05,2027-02-08")
    assert run(*args, ok=0)[1].startswith("18 working days") and run(*args, "--worked", "2027-02-20", ok=0)[1].startswith("19 working days")


@pytest.mark.parametrize("text, parts", [("Ihre Bestellung über 25 € ist da – bitte bis Freitag abholen. " * 2, 2), ("Ваш заказ готов. Заберите его до пятницы, магазин открыт до восьми вечера.", 2), ("आपका ऑर्डर तैयार है", 1)])
def test_sms(run, text, parts):
    assert run("sms-length-check/sms_length.py", text, ok=0)[1].startswith(f"{parts} part")


@pytest.mark.parametrize("day, shown", [("26.12.2026", "2026-12-26"), ("2026年12月26日", "2026-12-26"), ("26 déc. 2026", "2026-12-26"), ("1405/10/05", "2026-12-26"), ("26 дек 2026", "2026-12-26"), ("२६/१२/२०२६", "2026-12-26"), ("12/26/2026", "2026-12-26")])
def test_dates(run, day, shown):
    out = run("reorder-planner/reorder.py", "s.csv", "--lead-days", 7, files={"s.csv": f"date;product;quantity\n{day};Tee;3\n"})[1]
    assert f"to {shown}" in out, out


QR = [  # the text in a code, what it is, a field and its value, broken?
    ("00020101021229300012D156000000000510A93FO3230Q31280012D15600000001030812345678520441115802CN5914BEST TRANSPORT6007BEIJING64200002ZH0104最佳运输0202北京540523.7253031565502016233030412340603***0708A60086670902ME91320016A0112233449988770708123456786304A13A",
     "payment code", "amount", "CNY 23.72", False),  # example of EMVCo
    ("00020126580014br.gov.bcb.pix0136123e4567-e12b-12d1-a456-4266554400005204000053039865802BR5913Fulano de Tal6008BRASILIA62070503***63041D3D", "payment code", "payment system", "Pix, Brazil", False),  # Banco Central do Brasil
    ("00020101021129370016A000000677010111011300668999999995802TH53037646304FE29", "payment code", "phone", "+66 899999999", False),
    ("00020101021129370016A000000677010111011300668999999985802TH53037646304FE29", "payment code", "country", "TH", True),
    ("BCD\n002\n1\nSCT\nBPOTBEB1\nRed Cross of Belgium\nBE72000000001616\nEUR1\nCHAR\n\nUrgency fund\nSample EPC QR code", "SEPA", "to", "Red Cross of Belgium", False),  # European Payments Council
    ("0004A00090IFU27IV0J6HGGLIOTIBVHNQQJQ6LAVGNBT363HR13JC6C75G19O246KTT5G8LTLM67HOIATP4OOG8F8FDLJ6T26KFCB1690NEVPQVSG0", "Slovakia", "IBAN", "SK9611000000002918599669", False),  # npm bysquare
    ("SPD*1.0*ACC:CZ5855000000001265098001*AM:450.00*CC:CZK*DT:20121231*MSG:PLATBA ZA ZBOZI*X-VS:1234567890", "Czech", "amount", "CZK 450.00", False),
    ("K:PR|V:01|C:1|R:845000000040484987|N:JP EPS BEOGRAD\r\nBALKANSKA 13|I:RSD3596,13|SF:189|S:UPLATA PO RAČUNU|RO:97163220000111111111000", "Serbia", "account", "845000000040484987", False),
    ("upi://pay?pa=shop@okbank&pn=Ravi%20Stores&am=250.00&cu=INR", "UPI", "amount", "INR 250.00", False),
    ("ARVCb2JzIEJhc2VtZW50IFJlY29yZHMCDzEwMDAyNTkwNjcwMDAwMwMUMjAyMi0wNC0yNVQxNTozMDowMFoECjIxMDAxMDAuOTkFCTMxNTAxNS4xNQ==", "Saudi", "seller", "Bobs Basement Records", False),
    ("https://bank.gov.ua/qr/QkNECjAwMgoyClVDVAoK0s7CIM_w6Orr4OQKVUEyMTMyMjMxMzAwMDAwMjYwMDcyMzM1NjYwMDEKVUFIMTAwLjUwCjEyMzQ1Njc4CgoKzu_r4PLgCgo", "Ukraine", "message", "Оплата", False),
    ("HCT\n001\n1\nGIBAHUHB\nTeszt Elek\nHU42117730161111101800000000\nHUF1500\n20301231235959+1\n\nEbéd\n\n\n\n\n\n\n\n", "Hungary", "amount", "HUF 1500", False),
    ("|PL|61109010140000071219812874|012345|Firma Testowa|Opłata|||", "Poland", "amount", "PLN 123.45", False),
    ("UPNQR\n\n\n\n\nJanez Novak\nLepa ulica 33\nKoper\n00000010000\n\n\nGOSP\nNajemnina\n\nSI56020170014356205\nSI00225268\nČuk d.o.o.\nCesta 15\nLjubljana\n143\n", "Slovenia", "amount", "EUR 100.00", False),
    ("ST00012|Name=ООО Кит|PersonalAcc=40702810138250123017|BankName=БАНК|BIC=044525225|CorrespAcc=30101810400000000225|Sum=100000", "Russia", "amount", "RUB 1000.00", False),
    ("A:123456789*B:999999990*C:PT*D:FT*E:N*F:20191231*G:FT AB2019/0035*H:CSDF7T5H-0035*I1:PT*N:18400.00*O:98400.00*Q:kLp0*R:9999", "Portugal", "total in EUR", "98400.00", False),
    ("_R1-AT1_DEMO-CASH-BOX426_776730_2015-10-14T18:20:23_0,00_0,00_12,40_0,00_0,00_5iuBAvLbXBs=_2ba0_0GJb1Z", "Austria", "EUR at 13 %", "12,40", False),
    ("M1DESMARAIS/LUC       EABC123 YULFRAAC 0834 326J001A0025 100", "boarding pass", "flight", "AC 834", False),
    ("WIFI:T:WPA;S:Caf\\;é;P:a\\:b;;", "Wi-Fi", "password", "a:b", False), ("https://www.bbc.co.uk/news", "link", "belongs to", "bbc.co.uk", False),
    ("https://münchen.de/", "link", "belongs to", "münchen.de", False), ("https://paypal.com.secure-pay.example/x", "link", "belongs to", "secure-pay.example", True),
    ("https://google.com@evil.example/", "link", "belongs to", "evil.example", True), ("https://xn--80ak6aa92e.com/", "link", "belongs to", "xn--80ak6aa92e.com", True), ("https://example.com/app.apk", "link", "belongs to", "example.com", True),
]


@pytest.mark.parametrize("text, kind, field, value, broken", QR, ids=[f"{k} {i}" for i, (_, k, *_) in enumerate(QR)])
def test_qr_codes(text, kind, field, value, broken):
    r = load("qr-code-explainer/scripts/qr_explain.py").explain(text)
    assert kind in r.kind and dict(r.fields)[field] == value and bool(r.warn) == broken, (r.kind, r.fields, r.warn)


def test_qr_codes_that_give_an_account_away(run):
    for text in ("2@" + "Ab3/" * 12 + ",x", "tg://login?token=abc", "otpauth://totp/A:b@example.com?secret=JBSWY3DPEHPK3PXP", "https://wa.me/settings/linked_devices#2@x"):
        code, out = run("qr-code-explainer/qr_explain.py", text)
        assert code == 1 and "WARNING" in out and "JBSW" not in out


def test_qr_pictures(run):
    pytest.importorskip("cv2")
    from test_docs import QR as picture
    assert "example.com/menu" in run("qr-code-explainer/qr_explain.py", "--image", "p.png", ok=0, files={"p.png": picture})[1]
