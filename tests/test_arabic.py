import random
from decimal import Decimal

from test_everyday import load

BIG = {"ألف": 10 ** 3, "ألفا": 2000, "ألفان": 2000, "آلاف": 10 ** 3, "ألفًا": 10 ** 3, "مليون": 10 ** 6, "مليونا": 2 * 10 ** 6, "مليونان": 2 * 10 ** 6, "ملايين": 10 ** 6, "مليونًا": 10 ** 6,
       "مليار": 10 ** 9, "مليارا": 2 * 10 ** 9, "ملياران": 2 * 10 ** 9, "مليارات": 10 ** 9, "مليارًا": 10 ** 9}


def value(words, m):
    """Read Arabic number words back, written without looking at how the script builds them."""
    simple = {w: i for i, w in enumerate(m.ONES) if i} | {w: i for i, w in enumerate(m.ONES_F) if i} | {w: 10 * i for i, w in enumerate(m.TENS) if i > 1}
    simple |= {w: 100 * i for i, w in enumerate(m.HUNDREDS) if i} | {"مئتا": 200, "أحد": 1, "إحدى": 1, "اثنا": 2, "اثنتا": 2, "ثمانٍ": 8, "عشر": 10, "عشرة": 10}
    total = group = 0
    for w in words.split():
        w = w if w in simple or w in BIG else w[1:]
        if w in BIG:
            two = BIG[w] in (2000, 2 * 10 ** 6, 2 * 10 ** 9)
            total += BIG[w] if two or not group else group * BIG[w]
            group = 0
        else:
            group += simple[w]
    return total + group


def test_amounts_read_back(run):
    m = load("amount-in-words/scripts/amount_words.py")
    r = random.Random(8)
    for n in [*range(1, 1300), *(r.randrange(10 ** r.randint(3, 12)) + 1 for _ in range(4000))]:
        assert value(m.arabic(n), m) == n, (n, m.arabic(n))
        for noun, adjective in (("دينار", "عراقي"), ("ليرة", "تركي")):
            f, extra = m.forms(noun, adjective), 0
            text = m.arabic(n, f)
            for r in (1, 2):
                tail = " و" + m.arabic(r, f)
                if n > 100 and text.endswith(tail):
                    text, extra = text[:-len(tail)], r
            if n > 2:
                kind = f[2] if 3 <= n % 100 <= 10 else f[3] if n % 100 > 10 else f[0]
                assert text.endswith(" " + kind) and value(text[:-len(kind) - 1], m) + extra == n, (n, text)


def test_amount_grammar(run):
    m = load("amount-in-words/scripts/amount_words.py")
    w = lambda x, c: m.write(Decimal(x), c, "ar")[4:-7]
    for amount, code, text in (
        ("1", "IQD", "دينار عراقي واحد"), ("2", "IQD", "ديناران عراقيان"), ("3", "IQD", "ثلاثة دنانير عراقية"), ("10", "SAR", "عشرة ريالات سعودية"),
        ("11", "IQD", "أحد عشر دينارًا عراقيًا"), ("100", "IQD", "مئة دينار عراقي"), ("200", "IQD", "مئتا دينار عراقي"), ("250", "IQD", "مئتان وخمسون دينارًا عراقيًا"),
        ("1000", "IQD", "ألف دينار عراقي"), ("2000", "IQD", "ألفا دينار عراقي"), ("2500", "IQD", "ألفان وخمسمئة دينار عراقي"), ("1200", "IQD", "ألف ومئتا دينار عراقي"),
        ("200000", "IQD", "مئتا ألف دينار عراقي"), ("3000005", "USD", "ثلاثة ملايين وخمسة دولارات أمريكية"), ("14000", "IQD", "أربعة عشر ألف دينار عراقي"), ("14500", "IQD", "أربعة عشر ألفًا وخمسمئة دينار عراقي"),
        ("101", "IQD", "مئة دينار عراقي ودينار عراقي واحد"), ("2002", "IQD", "ألفا دينار عراقي وديناران عراقيان"), ("102000", "IQD", "مئة ألف وألفا دينار عراقي"),
        ("21", "TRY", "إحدى وعشرون ليرة تركية"), ("201", "TRY", "مئتا ليرة تركية وليرة تركية واحدة"), ("50000000", "IQD", "خمسون مليون دينار عراقي"),
        ("3", "TRY", "ثلاث ليرات تركية"), ("28", "TRY", "ثمانٍ وعشرون ليرة تركية"), ("12", "SYP", "اثنتا عشرة ليرة سورية"), ("2", "EUR", "اثنان يورو"),
        ("1250.5", "IQD", "ألف ومئتان وخمسون دينارًا عراقيًا وخمسمئة فلس"), ("0.08", "SAR", "ثماني هللات"), ("99.95", "SAR", "تسعة وتسعون ريالًا سعوديًا وخمس وتسعون هللة")):
        assert w(amount, code) == text, (amount, w(amount, code), text)
    _, out = run("amount-in-words/amount_words.py", "1,250.50", "٢٠", "--currency", "usd", ok=0)
    assert "One thousand two hundred fifty US dollars and fifty cents only" in out and "عشرون دولارًا أمريكيًا" in out
    assert "2 decimals" in run("amount-in-words/amount_words.py", "1.005", "--currency", "USD", ok=1)[1]


def test_hijri(run):
    s = "hijri-date-converter/hijri.py"
    assert "Saturday 2026-12-26 = 17 Rajab 1448 AH\nالسبت 17 رجب 1448هـ" in run(s, "2026-12-26", ok=0)[1]
    assert "2027-02-08 = 1 Ramadan 1448" in run(s, "--hijri", "1448-09-01", ok=0)[1]
    assert "Ramadan 1448 has 29 days" in run(s, "--hijri", "1448-09-30", ok=1)[1]
    assert "the table covers" in run(s, "1900-01-01", ok=1)[1]


def test_cleaner(run):
    m = load("arabic-text-cleaner/scripts/clean_ar.py")
    go = lambda t, **k: m.clean(t, **k)[0]
    for before, after in (
        ("مرحبا , كيف حالك ?", "مرحبا، كيف حالك؟"), ("علي و سارة و عمر", "علي وسارة وعمر"), ("السعر 1,250.75 دينار , شكرا", "السعر 1,250.75 دينار، شكرا"),
        ("جمـــيل", "جميل"), ("عام 1448هـ كان", "عام 1448هـ كان"), ("قال النبي ﷺ :", "قال النبي ﷺ :"), ("نعم،لا", "نعم، لا"), ("( نص )", "(نص)"),
        ("انظر https://x.com/a,b?c=1 و اكتب", "انظر https://x.com/a,b?c=1 واكتب"), ("`a , b ?` رمز", "`a , b ?` رمز"), ("Hello , world ?", "Hello , world ?"),
        ("ﻣﺮﺣﺒﺎ", "مرحبا"), ("كلمة  كلمة ", "كلمة كلمة"), ("أ، ب، و", "أ، ب، و"), ("هل {name} هنا ?", "هل {name} هنا؟"), ("وصل وقال", "وصل وقال"), ("خاص بـ Claude ولـ 21 عملة والـAPI", "خاص بـ Claude ولـ 21 عملة والـAPI"), ("قالـ لي", "قال لي")):
        assert go(before) == after, (before, go(before), after)
    assert go("١٢٫٥ و 3", digits="western") == "12.5 و 3" and go("12 كتابًا", digits="arabic") == "١٢ كتابًا" and go("كِتابٌ", harakat=False) == "كتاب"
    once = go("مرحبا , كيف ,, حالك ? ( نعم ) و لا ")
    assert go(once) == once
    code, out = run("arabic-text-cleaner/clean_ar.py", "a.txt", ok=1, files={"a.txt": "سؤال ?\n٥ و 6\n"})
    assert "question mark" in out and "both 123" in out
