#!/usr/bin/env python3
"""Scale the amounts of a recipe.

  python scale.py recipe.txt --servings 4 10
  python scale.py recipe.txt --pan 20 26          round pans, by diameter; 20x30 is a rectangle
  python scale.py recipe.txt --factor 0.5
  python scale.py recipe.txt --metric             American cups, ounces and °F in milliliters, grams and °C; also together with one of the above

Reads text, Word, saved web pages and PDF.
"""
import argparse
import math
import re
import sys
import unicodedata
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from files import read

MARKS = "".join(c for c in map(chr, range(0x300, 0x1E950)) if unicodedata.category(c)[0] == "M") + "\u200c\u200d"  # vowel signs, which \w leaves out
GLYPH = {"½": "1/2", "⅓": "1/3", "⅔": "2/3", "¼": "1/4", "¾": "3/4", "⅛": "1/8", "⅜": "3/8", "⅝": "5/8", "⅞": "7/8"}
SHOW = {Fraction(v): k for k, v in GLYPH.items()}
HALF, THIRD, QUARTER = """half نصف نیم media medio demi demie halbe halber halbes halbes mezzo mezza meia meio halve pół polovina пол половина пів yarım setengah nửa आधा आधी অর্ধেক আধা আধ חצי μισό μισή halv halvt puoli fél jumătate nusu kalahati half 半 ครึ่ง 반""".split(), \
    "third ثلث tercio tiers drittel terzo terço derde trzecia треть третина üçte sepertiga तिहाई שליש τρίτο tredjedel 三分之一".split(), "quarter ربع چارک cuarto quart viertel quarto kwart ćwierć четверть чверть çeyrek seperempat चौथाई पाव רבע τέταρτο kvart robo 四分之一".split()
WORDS = {**dict.fromkeys(HALF, "1/2"), **dict.fromkeys(THIRD, "1/3"), **dict.fromkeys(QUARTER, "1/4")}
# units that a kitchen measures in halves, thirds and quarters
SPOONS = set("""cup cups c tbsp tbs tblsp tsp tablespoon tablespoons teaspoon teaspoons pint pints quart quarts stick sticks كوب أكواب اكواب كوبان ملعقة ملاعق معلقة فنجان
taza tazas cucharada cucharadas cucharadita cucharaditas cda cdas cdta cdtas cdita tasse tasses cuillère cuillères cuillerée cuillerées càs càc cas cac tassen el tl esslöffel teelöffel
tazza tazze cucchiaio cucchiai cucchiaino cucchiaini xícara xícaras chávena chávenas colher colheres kop kopje kopjes eetlepel eetlepels theelepel theelepels
szklanka szklanki szklanek łyżka łyżki łyżek łyżeczka łyżeczki łyżeczek стакан стакана стаканов ложка ложки ложек ст ч склянка склянки склянок ложок чашка чашки чашек
bardak bardağı fincan kaşık kaşığı sdm sdt sendok cangkir gelas muỗng thìa chén cốc tách कप चम्मच प्याला কাপ চামচ کپ چمچ پیمانه قاشق لیوان כוס כוסות כף כפות כפית כפיות
φλιτζάνι φλιτζάνια κουταλιά κουταλιές κουταλάκι κουταλάκια msk tsk spsk ss ts rkl hrnek hrnky lžíce lžička lžičky csésze evőkanál teáskanál ek tk cană căni lingură linguri linguriță lingurițe
kikombe vikombe kijiko vijiko tasa kutsara kutsarita 杯 大勺 小勺 汤匙 湯匙 茶匙 勺 カップ 大さじ 小さじ 큰술 작은술 컵 숟가락 ช้อนโต๊ะ ช้อนชา ถ้วย""".split())
SMALL = set("""g gr gram grams gramm gramme grammes gramo gramos grammi grammo grama gramas gramów gramy ml mg cc غرام غم جرام غ مل гр г грамм граммов грамів мл γρ γραμμάρια גרם מ״ל ग्राम मिली गाम গ্রাম মিলি گرام گرم 克 公克 毫升 グラム ミリリットル 그램 밀리리터 กรัม มล gramu mililita""".split())
LARGE = set("""kg l lt lb lbs oz liter litre liters litres litro litros litri litr litry litrů litri kilo kilos cl dl кг л литр литра литров літр κιλό κιλά λίτρο λίτρα كيلو كغ كغم لتر کیلو لیتر کلو لیٹر ק״ג ליטר किलो लीटर কেজি লিটার 公斤 千克 升 公升 キロ リットル 킬로 리터 กก กิโล ลิตร kilogramu lita""".split())
CAREFUL = re.compile(r"(?<![^\W\d_])(?:salt|baking (?:powder|soda)|yeast|pepper|chil[il]i?|cayenne|cloves?|nutmeg|gelatin\w*|sal|pimienta|levadura|bicarbonat\w*|polvo de hornear|clavos?|nuez moscada|sel|poivre|levure|piment|girofle|muscade|gélatine"
                     r"|salz|pfeffer|hefe|trockenhefe|natron|backpulver|nelken?|muskat\w*|sale|pepe|lievito|peperoncino|garofano|noce moscata|pimenta|fermento|cravos?|noz-moscada|zout|peper|gist|bakpoeder|sól|soli|pieprzu?|drożdż\w*|proszku? do pieczenia|sod[ay]"
                     r"|соль|соли|переца?|перца|дрожж\w*|сод[аы]|разрыхлител\w*|сіль|солі|перець|дріждж\w*|tuz|biber|karabiber|maya|kabartma tozu|karbonat|garam|merica|lada|ragi|cabai|cengkeh|muối|tiêu|men|bột nở"
                     r"|jäst|peppar|bakpulver|peb[eé]r|gær|gjær|bagepulver|bakepulver|suolaa?|pippuria?|hiivaa?|leivinjauhe\w*|sůl|pepře?|droždí|kypřicí|prášku? do pečiva|só|bors|élesztő|sütőpor|sare|piper|drojdie|praf de copt|αλάτι|πιπέρι|μαγιά"
                     r"|chumvi|pilipili|hamira|asin|paminta|lebadura)(?![^\W\d_])|ملح|خميرة|بيكن[جغ]|بيكربونات|فلفل|بهارات|هيل|قرنفل|جيلاتين|نمک|مخمر|خمیر|مرچ|מלח|פלפל|שמרים|אבקת אפייה|नमक|मिर्च|खमीर|यीस्ट|बेकिंग|लौंग|লবণ|মরিচ|ইস্ট"
                     r"|盐|鹽|酵母|胡椒|辣椒|小苏打|小蘇打|泡打粉|丁香|塩|こしょう|イースト|重曹|ベーキング|唐辛子|ゼラチン|소금|후추|이스트|베이킹|고춧가루|เกลือ|พริกไทย|ยีสต์|ผงฟู", re.I)
PIECES = set("""pcs pc piece pieces pz stück stk stuks st szt sztuki ks db kpl buc unidad unidades unidade ud uds pièce pièces pezzo pezzi шт штука штуки штук adet tane buah butir siung lembar batang quả củ cái lá عدد حبة حبات فص فصوص דانه دانه יח
个 個 根 片 瓣 颗 顆 把 只 隻 本 枚 束 缶 袋 丁 株 かけ 개 장 쪽 마리 대 모 ฟอง ลูก หัว กลีบ ต้น ใบ नग টি""".split())
BEFORE = "大さじ|小さじ|大匙|小匙|カップ"  # Japanese units stand before the number
TIME = r"\s*(?:°|℃|min|мин|хв|час|hour|std|stund|heure|hora|ora[^\W\d_]*|分|時|时|小时|분|시간|นาที|ชั่วโมง|phút|giờ|saat|dk|मिनट|دقي?ق|ساعة|jam|menit)"
AND = r"(?:and|y|e|et|und|en|i|и|і|ve|dan|و|और|と|又)"
NUM = r"\d+\s+\d+/\d+|\d+/\d+|\d+(?:[.,]\d+)?"
LINE = re.compile(rf"^(\s*(?:[-*•・]\s*)?)({NUM})(?:\s*(?:-|–|~|to|إلى|تا|a|à|bis|até|do|до|ila|sampai|đến|से|至|到|から)\s*({NUM}))?(\s*)((?:[^\W\d_]|[{MARKS}])*)(.*)$", re.S)

LATE = re.compile(rf"^(.*?)([:：=]\s*|\s+[-–—]\s*|[–—]\s*|\s+|(?<=[\u3040-\u9fff\uac00-\ud7af]))({NUM})(?:\s*[-–~～]\s*({NUM}))?(\s*)((?:[^\W\d_]|[{MARKS}])*)(\D*)$", re.S)


def clean(line):
    line = "".join(str(int(c)) if c.isdecimal() and not c.isascii() else c for c in unicodedata.normalize("NFC", line)).replace("٫", ".")
    for k, v in GLYPH.items():
        line = re.sub(rf"(\d)?\s*{k}", lambda m: f"{m[1]} {v}" if m[1] else v, line)
    names = "|".join(sorted(map(re.escape, WORDS), key=len, reverse=True))
    line = re.sub(rf"(\d)\s*{AND}\s*({names}|\d/\d)(?![^\W\d_])", lambda m: f"{m[1]} {WORDS.get(m[2].lower(), m[2])}", line, flags=re.I)
    return re.sub(rf"^(\s*(?:[-*•・]\s*)?|.*(?:[:：]\s*|\s[-–—]\s+))({names})(?:(?:\s+)|(?<=[\u3040-\u9fff\u0e00-\u0e7f])|-?(?=стакан|склянк|чашк|ложк|литр|літр|кило))", lambda m: f"{m[1]}{WORDS[m[2].lower()]} ", line, flags=re.I)


def value(text):
    return sum(Fraction(x.replace(",", ".")) for x in text.split())


def kind(unit, rest):
    """The table a unit belongs to. "su bardağı" and "छोटा चम्मच" name it with the second word."""
    second = re.match(rf"[\s.]*((?:[^\W\d_]|[{MARKS}])+)", rest)
    first = unit.lower()
    for table in (SMALL, LARGE, SPOONS):
        if first in table or table is SPOONS and second and second[1].lower() in table and first not in SMALL | LARGE:
            return table
    joined = next((w for w in sorted(SPOONS | SMALL | LARGE, key=len, reverse=True) if not w.isascii() and re.match("[\u3040-\u9fff\uac00-\ud7af\u0e00-\u0e7f]", w) and first.startswith(w)), None)
    return next((t for t in (SMALL, LARGE, SPOONS) if joined in t), None)


def late(line):
    """The parts of a line with the amount at its end, such as "Мука: 200 г" or "醤油 大さじ2". A bare number, as in "flour type 550", is none."""
    m = LATE.match(line)
    if not m or not re.search(r"[^\W\d_]", m[1]) or re.match(TIME, m[6] + m[7], re.I):
        return None
    before, mark, low, high, space, unit, rest = m.groups()
    front = re.search(f"(?:{BEFORE})$", before)
    piece = unit.lower() in PIECES or any(unit.startswith(p) for p in PIECES if not p.isascii() and "\u3000" < p[0] < "\ud7b0" or "\u0e00" < p[0] < "\u0e7f")
    return (before + mark, low, high, space, unit, rest, front[0] if front else unit) if mark.strip() or front or piece or kind(unit, rest) else None


def nice(v, unit, rest="", comma=False):
    """The amount as a cook would write it, and whether rounding changed it by more than 5%."""
    table = kind(unit, rest)
    if table is SMALL:
        step = 5 if v >= 100 else 1 if v >= 10 else Fraction(1, 2)
        r = max(round(v / step) * step, Fraction(1, 2))
        text = f"{float(r):g}".replace(".", "," if comma else ".")
    elif table is LARGE:
        r = Fraction(round(v * 100), 100)
        text = f"{float(r):g}".replace(".", "," if comma else ".")
    else:
        parts = [Fraction(0), Fraction(1), *SHOW] if table is SPOONS else [Fraction(0), Fraction(1, 2), Fraction(1)]
        whole = v.numerator // v.denominator
        r = whole + min(parts, key=lambda x: abs(v - whole - x))
        r = r or min(p for p in parts if p)
        whole, rest = divmod(r, 1)
        text = f"{whole or ''}{SHOW.get(rest, '')}"
    return text, abs(r - v) > v / 20


# American measures in milliliters or grams. A dry cup of the kitchen is 240 ml, a teaspoon 5 ml.
METRIC = [(r"fl(?:uid|\.)?\s*(?:oz|ounces?)\.?", 30, "ml"), (r"cups?|c\.", 240, "ml"), (r"tablespoons?|tbsps?\.?|tbs\.?|tblsp\.?", 15, "ml"), (r"teaspoons?|tsps?\.?", 5, "ml"), (r"pints?|pt\.?", 473, "ml"),
          (r"quarts?|qt\.?", 946, "ml"), (r"gallons?|gal\.?", 3785, "ml"), (r"sticks?(?= (?:of )?(?:\w+ )?butter)", 113, "g"), (r"pounds?|lbs?\.?", 454, "g"), (r"ounces?|oz\.?", Fraction(2835, 100), "g"), (r"inch(?:es)?", Fraction(254, 100), "cm")]


def shown_exactly(v):
    whole, rest = divmod(v, 1)
    return f"{whole} {rest}" if whole and rest else str(v)


def metric(line):
    """2 cups flour becomes 480 ml flour, and 350°F becomes 175 °C. Small spoons stay spoons, because every kitchen has them."""
    celsius = lambda m: f"{round((int(m[1]) - 32) * 5 / 9 / 5) * 5} °C"
    line = re.sub(r"\b(\d{2,3})\s*(?:°\s*F\b|º\s*F\b|degrees F(?:ahrenheit)?\b|F\b(?=[^\w]|$))", celsius, line)

    def turn(m):
        for name, size, unit in METRIC:
            if re.fullmatch(name.split("(?=")[0], m[3].lower()):
                values = [value(x) * size for x in (m[1], m[2]) if x]
                if size in (5, 15) and max(values) < 60 or max(values) >= 10000:
                    return m[0]
                step = 1 if unit == "cm" else 5 if max(values) < 250 else 10
                shown = [f"{max(round(v / step) * step, step):g}" for v in map(float, values)]
                return "-".join(dict.fromkeys(shown)) + f" {unit}"
        return m[0]
    names = "|".join(n for n, _, _ in METRIC)
    return re.sub(rf"(?<![\w./])({NUM})(?:\s*(?:-|–|to)\s*({NUM}))?[\s-]*({names})(?![^\W\d_])", turn, line, flags=re.I)


def area(pan):
    sides = [float(x) for x in re.split(r"[x×*]", pan.lower())]
    return math.pi * sides[0] ** 2 / 4 if len(sides) == 1 else sides[0] * sides[1]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--servings", nargs=2, metavar=("FROM", "TO"))
    g.add_argument("--pan", nargs=2, metavar=("FROM", "TO"))
    g.add_argument("--factor")
    p.add_argument("--metric", action="store_true", help="turn American cups, ounces, pounds and °F into ml, g and °C")
    a = p.parse_args()
    if not (a.servings or a.pan or a.factor or a.metric):
        p.error("say what to do: --servings, --pan, --factor or --metric")
    try:
        factor = (Fraction(a.servings[1]) / Fraction(a.servings[0]) if a.servings else Fraction(a.factor) if a.factor
                  else Fraction(area(a.pan[1]) / area(a.pan[0])).limit_denominator(1000) if a.pan else Fraction(1))
        assert factor > 0
    except (ValueError, ZeroDivisionError, AssertionError):
        sys.exit("error: the sizes must be numbers above zero")
    say = (lambda x: print(metric(clean(x)))) if a.metric else print
    print(f"times {float(factor):.2f}\n" if factor != 1 else "")
    careful, rounded, plain = [], [], []
    recipe = read(a.file)
    comma = bool(re.search(r"\d,\d", recipe)) and not re.search(r"\d\.\d", recipe)  # write 2,5 where the recipe does
    for line in recipe.splitlines():
        m = LINE.match(clean(line))
        parts = (*m.groups(), m[5]) if m else late(clean(line))
        if not parts or factor == 1:
            say(line)
            if line.strip() and not parts and factor != 1:
                plain.append(line.strip())
            continue
        lead, low, high, space, unit, rest, measure = parts
        texts = [nice(value(x) * factor, measure, rest, comma) for x in (low, high) if x]
        if a.metric:
            head, end = f"{lead}{'-'.join(shown_exactly(value(x) * factor) for x in (low, high) if x)}{space}{unit}", metric(rest)
            if (new := metric(head + rest)) != head + end:  # the amount itself has another unit now
                print(new)
                continue
            rest = end
        print(f"{lead}{'-'.join(t for t, _ in texts)}{space}{unit}{rest}")
        name = f"{unit}{rest}".strip() if m else lead.strip(" :：=-–—*•・")
        if any(off for _, off in texts):
            rounded.append(f"{name}: exactly {float(value(low) * factor):.2f}")
        if CAREFUL.search(name) and not Fraction(2, 3) <= factor <= Fraction(3, 2):
            careful.append(name)
    for title, items in (("start lower and adjust to taste or rise", careful), ("rounded by more than 5%", rounded),
                         ("no amount found, kept as written", plain)):
        if items:
            print(f"\n{title}:")
            for x in items:
                print(f"  {x}")


if __name__ == "__main__":
    main()
