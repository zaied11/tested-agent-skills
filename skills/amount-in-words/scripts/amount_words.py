#!/usr/bin/env python3
"""Write amounts of money in words, in Arabic and English.

  python amount_words.py 1250.500 --currency IQD
  python amount_words.py 99.95 1000000 --currency SAR --lang ar
  python amount_words.py --list
"""
import argparse
import re
import sys
from decimal import Decimal

sys.stdout.reconfigure(encoding="utf-8")
# name: (one, two, 3 to 10, 11 to 99, feminine?)
NOUNS = {
    "دينار": ("دينار", "ديناران", "دنانير", "دينارًا", False), "ريال": ("ريال", "ريالان", "ريالات", "ريالًا", False),
    "درهم": ("درهم", "درهمان", "دراهم", "درهمًا", False), "جنيه": ("جنيه", "جنيهان", "جنيهات", "جنيهًا", False),
    "دولار": ("دولار", "دولاران", "دولارات", "دولارًا", False), "يورو": ("يورو", "اثنان يورو", "يورو", "يورو", False),
    "ليرة": ("ليرة", "ليرتان", "ليرات", "ليرة", True), "فلس": ("فلس", "فلسان", "فلوس", "فلسًا", False),
    "هللة": ("هللة", "هللتان", "هللات", "هللة", True), "بيسة": ("بيسة", "بيستان", "بيسات", "بيسة", True),
    "قرش": ("قرش", "قرشان", "قروش", "قرشًا", False), "سنت": ("سنت", "سنتان", "سنتات", "سنتًا", False),
    "بنس": ("بنس", "بنسان", "بنسات", "بنسًا", False), "مليم": ("مليم", "مليمان", "مليمات", "مليمًا", False),
    "سنتيم": ("سنتيم", "سنتيمان", "سنتيمات", "سنتيمًا", False),
}
# code: (noun, adjective, small unit, decimals, English: one, many, small one, small many)
MONEY = {
    "IQD": ("دينار", "عراقي", "فلس", 3, "Iraqi dinar", "Iraqi dinars", "fils", "fils"), "SAR": ("ريال", "سعودي", "هللة", 2, "Saudi riyal", "Saudi riyals", "halala", "halalas"),
    "AED": ("درهم", "إماراتي", "فلس", 2, "UAE dirham", "UAE dirhams", "fils", "fils"), "KWD": ("دينار", "كويتي", "فلس", 3, "Kuwaiti dinar", "Kuwaiti dinars", "fils", "fils"),
    "BHD": ("دينار", "بحريني", "فلس", 3, "Bahraini dinar", "Bahraini dinars", "fils", "fils"), "QAR": ("ريال", "قطري", "درهم", 2, "Qatari riyal", "Qatari riyals", "dirham", "dirhams"),
    "OMR": ("ريال", "عماني", "بيسة", 3, "Omani rial", "Omani rials", "baisa", "baisas"), "JOD": ("دينار", "أردني", "فلس", 3, "Jordanian dinar", "Jordanian dinars", "fils", "fils"),
    "EGP": ("جنيه", "مصري", "قرش", 2, "Egyptian pound", "Egyptian pounds", "piastre", "piastres"), "SDG": ("جنيه", "سوداني", "قرش", 2, "Sudanese pound", "Sudanese pounds", "piastre", "piastres"),
    "YER": ("ريال", "يمني", "فلس", 2, "Yemeni rial", "Yemeni rials", "fils", "fils"), "SYP": ("ليرة", "سوري", "قرش", 2, "Syrian pound", "Syrian pounds", "piastre", "piastres"),
    "LBP": ("ليرة", "لبناني", "قرش", 2, "Lebanese pound", "Lebanese pounds", "piastre", "piastres"), "MAD": ("درهم", "مغربي", "سنتيم", 2, "Moroccan dirham", "Moroccan dirhams", "centime", "centimes"),
    "TND": ("دينار", "تونسي", "مليم", 3, "Tunisian dinar", "Tunisian dinars", "millime", "millimes"), "DZD": ("دينار", "جزائري", "سنتيم", 2, "Algerian dinar", "Algerian dinars", "centime", "centimes"),
    "LYD": ("دينار", "ليبي", "درهم", 3, "Libyan dinar", "Libyan dinars", "dirham", "dirhams"), "TRY": ("ليرة", "تركي", "قرش", 2, "Turkish lira", "Turkish liras", "kurus", "kurus"),
    "USD": ("دولار", "أمريكي", "سنت", 2, "US dollar", "US dollars", "cent", "cents"), "EUR": ("يورو", "", "سنت", 2, "euro", "euros", "cent", "cents"),
    "GBP": ("جنيه", "إسترليني", "بنس", 2, "pound sterling", "pounds sterling", "penny", "pence"),
}
ONES = "- واحد اثنان ثلاثة أربعة خمسة ستة سبعة ثمانية تسعة عشرة".split()
ONES_F = "- واحدة اثنتان ثلاث أربع خمس ست سبع ثماني تسع عشر".split()
TENS = "- - عشرون ثلاثون أربعون خمسون ستون سبعون ثمانون تسعون".split()
HUNDREDS = "- مئة مئتان ثلاثمئة أربعمئة خمسمئة ستمئة سبعمئة ثمانمئة تسعمئة".split()
SCALES = [None, ("ألف", "ألفان", "آلاف", "ألفًا"), ("مليون", "مليونان", "ملايين", "مليونًا"), ("مليار", "ملياران", "مليارات", "مليارًا"), ("تريليون", "تريليونان", "تريليونات", "تريليونًا")]
EN = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
EN_TENS = "- - twenty thirty forty fifty sixty seventy eighty ninety".split()
EN_SCALES = ["", " thousand", " million", " billion", " trillion"]


def small(n, feminine):
    """1 to 999 in Arabic. feminine: the counted word is feminine."""
    out, rest, ones = [], n % 100, ONES_F if feminine else ONES
    if n >= 100:
        out.append(HUNDREDS[n // 100])
    if 1 <= rest <= 10:
        out.append(ones[rest])
    elif rest == 11:
        out.append("إحدى عشرة" if feminine else "أحد عشر")
    elif rest == 12:
        out.append("اثنتا عشرة" if feminine else "اثنا عشر")
    elif 13 <= rest <= 19:
        out.append(f"{ones[rest - 10]} {'عشرة' if feminine else 'عشر'}")
    elif rest:
        if rest % 10:
            out.append({1: "إحدى", 8: "ثمانٍ"}.get(rest % 10, ones[rest % 10]) if feminine else ones[rest % 10])
        out.append(TENS[rest // 10])
    return " و".join(out)


def arabic(n, forms=None):
    """A whole number with the thing it counts: forms = (one, two, few, many, feminine)."""
    one, two, few, many, feminine = forms or ("", "", "", "", False)
    if not n:
        return f"صفر {one}".strip()
    if n <= 2 and forms:
        return f"{one} {'واحدة' if feminine else 'واحد'}" if n == 1 else two
    if n > 100 and 1 <= n % 100 <= 2 and forms:  # like "ألف ليلة وليلة": the thing is named twice
        return f"{arabic(n - n % 100, forms)} و{arabic(n % 100, forms)}"
    parts, groups, left = [], [], n
    while left:
        groups.append(left % 1000)
        left //= 1000
    for i in range(len(groups) - 1, 0, -1):
        g, scale = groups[i], SCALES[i]
        if g > 100 and 1 <= g % 100 <= 2:
            parts.append(f"{small(g - g % 100, False).replace('مئتان', 'مئتا')} {scale[0]}")
            g %= 100
        if 1 <= g <= 2:
            parts.append(scale[g - 1])
        elif g:
            count = "مئتا" if g == 200 else small(g, False)
            parts.append(f"{count} {scale[2 if 3 <= g % 100 <= 10 else 3 if g % 100 > 10 else 0]}")
    if groups[0]:
        parts.append(small(groups[0], feminine))
    text = " و".join(parts)
    if not forms:
        return text
    rest = n % 100
    if not rest:  # the last word stands right before the noun: no nun of the dual, no tanween
        text = text[:-1] if text.endswith("ان") else text[:-2] if text.endswith("ًا") else text
    return f"{text} {few if 3 <= rest <= 10 else many if rest else one}"


def forms(noun, adjective):
    one, two, few, many, feminine = NOUNS[noun]
    if not adjective:
        return NOUNS[noun]
    if feminine:
        return f"{one} {adjective}ة", f"{two} {adjective}تان", f"{few} {adjective}ة", f"{many} {adjective}ة", True
    return f"{one} {adjective}", f"{two} {adjective}ان", f"{few} {adjective}ة", f"{many} {adjective}ًا", False


def english(n):
    if not n:
        return "zero"
    out, i = [], 0
    while n:
        g = n % 1000
        if g:
            words = [f"{EN[g // 100]} hundred"] if g >= 100 else []
            r = g % 100
            if r:
                words.append(EN[r] if r < 20 else EN_TENS[r // 10] + (f"-{EN[r % 10]}" if r % 10 else ""))
            out.insert(0, " ".join(words) + EN_SCALES[i])
        n, i = n // 1000, i + 1
    return " ".join(out)


def write(amount, code, lang):
    if code == "none":
        return arabic(amount) if lang == "ar" else english(amount)
    noun, adjective, unit, decimals, one, many, unit_one, unit_many = MONEY[code]
    whole, part = divmod(int(amount * 10 ** decimals), 10 ** decimals)
    if lang == "ar":
        texts = ([arabic(whole, forms(noun, adjective))] if whole or not part else []) + ([arabic(part, NOUNS[unit])] if part else [])
        return f"فقط {' و'.join(texts)} لا غير"
    texts = ([f"{english(whole)} {one if whole == 1 else many}"] if whole or not part else []) + ([f"{english(part)} {unit_one if part == 1 else unit_many}"] if part else [])
    text = " and ".join(texts) + " only"
    return text[0].upper() + text[1:]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("amounts", nargs="*")
    p.add_argument("--currency", default="IQD", type=lambda s: s if s == "none" else s.upper())
    p.add_argument("--lang", choices=("ar", "en", "both"), default="both")
    p.add_argument("--list", action="store_true", help="show the currencies")
    a = p.parse_args()
    if a.list:
        for code, m in MONEY.items():
            print(f"{code}  {m[5]} ({10 ** m[3]} {m[7]})  {m[0]} {m[1]}{'ة' if NOUNS[m[0]][4] else ''}")
        return
    if not a.amounts or a.currency != "none" and a.currency not in MONEY:
        sys.exit("error: give an amount and a currency from --list")
    places = 0 if a.currency == "none" else MONEY[a.currency][3]
    for text in a.amounts:
        t = text.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩٫٬", "0123456789.,"))
        if not re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?|\d+(\.\d+)?", t):
            sys.exit(f"error: cannot read {text!r}. Write it like 1250.50 or 1,250.50")
        amount = Decimal(t.replace(",", ""))
        if amount != round(amount, places) or amount >= 10 ** 15:
            sys.exit(f"error: {text}: {a.currency} has {places} decimals, and the amount must be below 1,000,000,000,000,000")
        amount = int(amount) if a.currency == "none" else amount
        for lang in ("ar", "en") if a.lang == "both" else (a.lang,):
            print(write(amount, a.currency, lang))


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
