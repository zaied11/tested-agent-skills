#!/usr/bin/env python3
"""List what a job ad asks for and what a CV already shows, in any language, and what a program can miss in the CV.

  python match.py cv.docx job.txt          Word, OpenDocument, PDF, a saved web page or text
"""
import argparse
import re
import sys
import unicodedata
import warnings
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from files import load, read

MARKS = "".join(c for c in map(chr, range(0x300, 0x1E950)) if unicodedata.category(c)[0] == "M") + "\u200c\u200d"  # vowel signs, which \w leaves out
COMMON = {k: set(w.split()) for k, w in (line.split(": ", 1) for line in Path(__file__).with_name("common_words.txt").read_text(encoding="utf-8").splitlines())}
# words that every job ad uses, so they say nothing about this job
ADS = set("""above applicant applicants candidate candidates company days demonstrated each either etc excellent experience full great help ideal including join key knowledge least less looking minimum offer
part per plus position preferred proven related required requirements responsibilities role seeking skill skills strong such team together using value within work working
empresa experiencia años trabajo trabajar puesto buscamos ofrecemos requisitos conocimiento conocimientos candidato candidata persona equipo deseable imprescindible valorable capacidad habilidades funciones mínimo
entreprise expérience ans année travail travailler poste recherchons offrons profil recherché connaissance connaissances candidat candidate équipe souhaité capacité compétences missions minimum
unternehmen erfahrung erfahrungen jahre arbeit arbeiten stelle suchen bieten anforderungen kenntnisse bewerber wünschenswert fähigkeit aufgaben profil idealerweise gute guter sowie mehrjährige
azienda esperienza anni lavoro lavorare posizione cerchiamo offriamo requisiti conoscenza candidato squadra capacità competenze ottima buona minimo
experiência anos trabalho trabalhar vaga procuramos oferecemos requisitos conhecimento conhecimentos equipe equipa desejável capacidade habilidades
bedrijf ervaring jaar werken functie zoeken bieden eisen kennis kandidaat minimaal goede
firma firmy doświadczenie lat lata praca pracy stanowisko szukamy oferujemy wymagania znajomość kandydat zespół zespole umiejętność mile widziane dobra
компания компании опыт лет года работа работы работать должность ищем предлагаем требования знание знания кандидат команда команде умение навыки обязанности будет плюсом владение
компанія досвід років робота роботи посада шукаємо пропонуємо вимоги знання навички кандидат команда обовʼязки
şirket deneyim deneyimi yıl iş pozisyon arıyoruz aranan nitelikler bilgi bilgisi aday ekip tercihen en iyi ileri seviye
perusahaan pengalaman tahun kerja bekerja posisi mencari menawarkan persyaratan pengetahuan kandidat tim kemampuan minimal
företag erfarenhet år arbete tjänst söker erbjuder krav kunskap virksomhed erfaring arbejde stilling søger tilbyder yritys kokemus vuotta työ tehtävä haemme tarjoamme vaatimukset osaaminen
firma zkušenost zkušenosti roky let práce pozice hledáme nabízíme požadavky znalost znalosti uchazeč tým výhodou cég tapasztalat év munka pozíció keresünk elvárások ismeret csapat companie experiență ani muncă post căutăm oferim cerințe cunoștințe echipă
εταιρεία εμπειρία χρόνια έτη εργασία θέση ζητάμε προσφέρουμε απαιτήσεις γνώση υποψήφιος ομάδα
خبرة سنوات سنة العمل الوظيفة المهارات القدرة المؤهلات المتطلبات الشروط يجب لدينا خلال أكثر شركة شرکت سابقه سال تجربه کار موقعیت مهارت توانایی دانش شرایط מקצועי ניסיון שנים עבודה דרישות יתרון ידע יכולת חברה צוות
कंपनी अनुभव वर्ष वर्षों काम पद आवश्यकता आवश्यकताएँ ज्ञान उम्मीदवार टीम कौशल যোগ্যতা অভিজ্ঞতা বছর কাজ পদ দক্ষতা প্রতিষ্ঠান
公司 经验 经历 年 工作 职位 岗位 要求 任职 熟悉 具有 具备 能力 良好 优先 以上 负责 团队 相关 熟练 了解 掌握 較 經驗 經歷 職位 職務 條件 熟悉 具有 具備 良好 優先 負責 團隊 相關 熟練 瞭解 掌握
会社 経験 仕事 職種 募集 必須 歓迎 条件 資格 方 能力 以上 業務 担当 チーム できる 年 회사 경력 년 업무 직무 모집 자격 요건 우대 사항 이상 능력 담당 팀 가능 경험 보유
บริษัท ประสบการณ์ ปี งาน ตำแหน่ง คุณสมบัติ ความสามารถ ทีม ด้าน ใช้ ได้ดี มีประสบการณ์ kinh nghiệm năm công việc vị trí yêu cầu kỹ năng ứng viên uzoefu miaka kazi nafasi""".split())
NEEDS = r"""require|qualif|must have|you have|your profile|you bring|requisitos|perfil|exigences|profil|compétences|anforderung|voraussetzung|qualifikation|requisiti|competenze|vereisten|eisen|wymagania|требован|вимоги|aranan|nitelik|persyaratan|kualifikasi
|krav|kvalifikation|vaatimuk|požadavky|požiadavky|elvárás|cerințe|απαιτήσεις|προσόντα|متطلبات|المؤهلات|الشروط|شرایط|דרישות|आवश्यक|योग्यता|যোগ্যতা|要求|条件|條件|資格|必須|자격|요건|คุณสมบัติ|yêu cầu|vigezo""".replace("\n", "")
TOKEN = re.compile(rf"[^\W_](?:[\w+#{MARKS}]|[./&'’-](?=\w))*")
ENDS = ("ations", "ation", "ments", "ment", "ings", "ing", "ers", "ies", "ed", "er", "es", "s", "e", "y")
JOINED = [("Japanese", "[\u3040-\u30ff]", "janome"), ("Chinese", "[\u3400-\u9fff]", "jieba"), ("Thai", "[\u0e00-\u0e7f]", "pythainlp")]


def form(path, text):
    """What the programs of employers often lose or cannot find in this CV."""
    kind, z, _ = load(path)
    out, mail, phone = [], re.compile(r"[\w.+%-]{1,64}@[\w-]+\.\w"), re.compile(r"\+?\(?\d(?:[ ().\-/]{0,2}\d){7,14}")
    if kind == "docx":
        xml = z.read("word/document.xml").decode("utf-8", "replace")
        body = re.sub(r"<[^>]+>", "", xml.replace("</w:p>", "\n"))
        for what, pattern in (("email address", mail), ("phone number", phone)):
            if pattern.search(text) and not pattern.search(body):
                out.append(f"the {what} stands in the header or footer, which many programs skip; put it into the text")
        boxes = re.sub(r"<[^>]+>", " ", " ".join(re.findall(r"<w:txbxContent>(.*?)</w:txbxContent>", xml, re.S))).split()
        if boxes:
            out.append(f"text boxes hold {len(boxes)} words, such as '{' '.join(boxes[:5])}'; many programs do not read them")
        if xml.count("<w:tbl>") and len(re.findall(r"\w+", re.sub(r"<[^>]+>", " ", " ".join(re.findall(r"<w:tbl>.*?</w:tbl>", xml, re.S))))) > 0.3 * len(re.findall(r"\w+", body)):
            out.append("much of the text stands in tables, which some programs read in the wrong order")
    for what, pattern in (("email address", mail), ("phone number", phone)):
        if not pattern.search(text):
            out.append(f"no {what} found")
    return out


def spaced(text):
    """Chinese, Japanese and Thai do not separate words, so a library puts spaces between them."""
    for language, letters, package in JOINED:
        runs = re.findall(letters.replace("[", "[\u3400-\u9fff") + "+" if language == "Japanese" else letters + "+", text)
        if len(re.findall(letters, text)) < 0.15 * len(re.findall(r"[^\W\d_]", text)) or sum(map(len, runs)) <= 3.5 * len(runs):
            continue  # not this language, or somebody has put spaces between the words already
        warnings.filterwarnings("ignore")
        try:
            if package == "janome":
                from janome.tokenizer import Tokenizer
                cut = Tokenizer(wakati=True).tokenize
            elif package == "jieba":
                import jieba
                jieba.setLogLevel(60)
                cut = jieba.cut
            else:
                from pythainlp.tokenize import word_tokenize as cut
        except ImportError:
            sys.exit(f"error: {language} is written without spaces between words. Run: pip install {package}. Without it, put a space between the words of both texts first.")
        return "\n".join(" ".join(x for x in cut(line) if x.strip()) for line in text.split("\n"))
    return text


def stem(w):
    w = w.casefold().replace("’", "'")
    w = re.sub(r"^(وال|بال|لل|ال)(?=\w{3})", "", w)
    for e in ENDS:
        if w.endswith(e) and len(w) - len(e) >= 4 and w.isalpha():
            return w[:-len(e)]
    return w


def same(a, b):
    """Two forms of one word, such as продаж and продажи: most of it is the same from the start."""
    n = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    return n >= 4 and n >= 0.7 * max(len(a), len(b))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cv")
    p.add_argument("job")
    p.add_argument("--top", type=int, default=25)
    a = p.parse_args()
    whole = read(a.cv)
    cv, job = (spaced(unicodedata.normalize("NFC", x)) for x in (whole, read(a.job)))
    words = Counter(w.casefold() for w in TOKEN.findall(job))
    share = {k: sum(n for w, n in words.items() if w in ws) for k, ws in COMMON.items()}
    language = max(share, key=share.get)
    stop = COMMON[language] | COMMON["en"] | ADS
    have = {stem(t) for t in TOKEN.findall(cv)} | {stem(x) for t in TOKEN.findall(cv) for x in re.split(r"[/&-]", t) if x}
    cv_flat = " ".join(stem(t) for t in TOKEN.findall(cv))
    score, where, shown, listed = Counter(), {}, {}, False
    for line in job.splitlines():
        tokens = TOKEN.findall(line)
        bullet = bool(re.match(r"\s*(?:[-*•·▪◦–‧・●■○※]|\d+[.)、．])\s*", line))
        if tokens and not bullet:
            listed = bool(re.search(NEEDS, line, re.I)) and len(tokens) < 9
        for i, w in enumerate(tokens):
            tech = bool(re.search(r"[+#\d]|.[A-Z]|\w[./]\w", w)) and not re.sub("[.,]", "", w).isdigit()
            if w.casefold() in stop or w.isdigit() or len(w) < (4 if w.isascii() else 2) and not tech:
                continue
            k = stem(w)
            score[k] += 1 + 2 * tech + 2 * (bullet or listed)
            shown.setdefault(k, w)
            where.setdefault(k, line.strip())
            after = tokens[i + 1] if i + 1 < len(tokens) else ""
            if after.casefold() not in stop and len(after) > (3 if after.isascii() else 1) and f"{w} {after}" in line:
                pair = f"{k} {stem(after)}"
                score[pair] += 1
                shown.setdefault(pair, f"{w} {after}")
                where.setdefault(pair, line.strip())
    count = Counter(stem(t) for t in TOKEN.findall(job))
    terms = [(s, k) for k, s in score.items() if (s >= 3 if " " in k else s >= 3 or count[k] >= 2)]
    if not terms:
        sys.exit("error: the job ad is too short to compare")
    terms.sort(key=lambda x: (-x[0], x[1]))
    has = lambda k: k in have or language != "en" and any(same(k, h) for h in have)
    there = {k: k in cv_flat or " " in k and language != "en" and all(map(has, k.split())) if " " in k else has(k) for _, k in terms}
    found, missing = [shown[k] for _, k in terms if there[k]], [(shown[k], where[k]) for _, k in terms if not there[k]]
    print(f"{len(TOKEN.findall(cv))} words in the CV, {len(terms)} important terms in the ad: {len(found)} are in the CV, {len(missing)} are not\n")
    print("not in the CV yet:")
    for word, line in missing[:a.top]:
        print(f"  {word}  <- {line[:110]}")
    print("\nalready there: " + (", ".join(found[:40]) or "nothing"))
    if notes := form(a.cv, whole):
        print("\nform of the CV:", *(f"  {x}" for x in notes), sep="\n")


if __name__ == "__main__":
    main()
