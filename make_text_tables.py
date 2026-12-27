#!/usr/bin/env python3
"""Write the tables of the text editions in directory/deploy, shop, home, desk and pages.

  python make_text_tables.py

Every number comes from the program of the same skill, so that both editions say the same. tests/test_text_editions.py checks that the tables are up to
date.
"""
import colorsys
import importlib.util
import math
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent
line = lambda cells: "| " + " | ".join(str(c) for c in cells) + " |"


def program(plugin, skill, script):
    """The module of a program, such as program("developers", "cron-explainer", "cron")."""
    folder = ROOT / "plugins" / plugin / "skills" / skill / "scripts"
    sys.path.insert(0, str(folder))
    try:
        spec = importlib.util.spec_from_file_location("table_" + script, folder / f"{script}.py")
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    finally:
        sys.path.remove(str(folder))


def table(head, rows):
    return "\n".join([line(head), "|" + "---|" * len(head), *map(line, rows)]) + "\n"


# --- deploy: invisible-characters

# Latin letters and the numbers of Cyrillic and Greek letters that look like them. The letters themselves are left out here on purpose.
TWINS = {"a": (1072, 945), "c": (1089,), "d": (1281,), "e": (1077,), "h": (1211,), "i": (1110, 953), "j": (1112,), "k": (954,), "o": (1086, 959), "p": (1088, 961),
         "q": (1307,), "s": (1109,), "u": (965,), "v": (957,), "w": (1309,), "x": (1093, 967), "y": (1091,), "A": (1040, 913), "B": (1042, 914), "C": (1057,),
         "E": (1045, 917), "G": (1292,), "H": (1053, 919), "I": (1030, 921), "J": (1032,), "K": (1050, 922), "M": (1052, 924), "N": (925,), "O": (1054, 927),
         "P": (1056, 929), "Q": (1306,), "S": (1029,), "T": (1058, 932), "W": (1308,), "X": (1061, 935), "Y": (1059, 1198, 933), "Z": (918,)}


def signs():
    m = program("developers", "hidden-character-scan", "scan_hidden")
    name = lambda c: (unicodedata.name(c, "") or {"\u0085": "next line"}.get(c, "")).lower()
    row = lambda c, do: (ord(c), f"U+{ord(c):04X}", name(c), do)
    breaks = "\u2028\u2029\u0085"
    parts = [
        "# Signs that nobody sees\n",
        "The first column is what `=UNICODE()` gives. **odd** signs break lookups, searches and passwords. **danger** signs can show something other than what is"
        "\nreally there: a person looks at the place before they are taken out.\n",
        "## Odd: spaces that are not the normal space\n",
        "The normal space is 32.\n",
        table(["Number", "Code", "Name", "Put in its place"], [row(c, "a line break" if c in breaks else "a normal space") for c in m.SPACES]),
        "## Odd: signs without width\n",
        table(["Number", "Code", "Name", "Put in its place"], [row(c, "nothing") for c in m.NOTHING + m.JOINERS + m.MARKS]),
        "The two joiners and the three marks belong to Persian, Urdu, Arabic, Hebrew and Indian languages, and the joiner 8205 also into emoji. 65279 is normal as"
        "\nthe very first sign of a file.\n",
        "Control characters are odd as well: 0 to 8, 11, 12, 14 to 31 and 127. Put nothing in their place.\n",
        "## Danger: signs that turn the order of the text\n",
        table(["Number", "Code", "Name", "What it does"], [row(c, "the text on the screen stands in another order than in the file") for c in m.REORDER]),
        "## Danger: empty places that count as letters\n",
        table(["Number", "Code", "Name", "What it does"], [row(c, "code can hide a name in it") for c in "\u115f\u1160\u3164\uffa0"]),
        "## Danger: tags\n",
        "917504 to 917631 (U+E0000 to U+E007F). Whole sentences can be written with them that nobody sees. They belong only into the flags of England, Scotland and"
        "\nWales.\n",
        "## Danger: letters of another alphabet\n",
        "One of these inside a word with English letters makes another word out of it, for example in the address of a bank.\n",
        table(["Looks like", "Normal number", "Cyrillic", "Greek"],
              [(k, ord(k), ", ".join(str(x) for x in v if x > 1023) or "", ", ".join(str(x) for x in v if x < 1024) or "") for k, v in TWINS.items()]),
    ]
    return "\n".join(parts)


# --- deploy: migration-locks

# One example for each rule of the program, in the same order.
SQL = ["DROP TABLE old_orders", "TRUNCATE carts", "DROP SCHEMA shop CASCADE", "ALTER TABLE users DROP COLUMN phone", "DELETE FROM carts", "UPDATE users SET active = true",
       "ALTER TABLE users ADD COLUMN country text NOT NULL", "ALTER TABLE users ADD COLUMN token uuid DEFAULT gen_random_uuid()", "CREATE INDEX orders_date ON orders (created_at)",
       "DROP INDEX orders_date", "REINDEX TABLE orders", "ALTER TABLE orders ALTER COLUMN id TYPE bigint", "ALTER TABLE users ALTER COLUMN email SET NOT NULL",
       "ALTER TABLE orders ADD CONSTRAINT orders_user FOREIGN KEY (user_id) REFERENCES users (id)", "ALTER TABLE users ADD CONSTRAINT users_email UNIQUE (email)", "VACUUM FULL orders",
       "LOCK TABLE orders", "ALTER TABLE users RENAME COLUMN name TO full_name", "ALTER TYPE status RENAME VALUE 'new' TO 'open'"]
FINE = [("CREATE TABLE ...", "new and empty"), ("ALTER TABLE users ADD COLUMN phone text", "quick, whatever the size of the table"),
        ("ALTER TABLE users ADD COLUMN active boolean DEFAULT true", "quick from PostgreSQL 11 on, because the value is the same for all rows"),
        ("ALTER TABLE users ALTER COLUMN phone DROP NOT NULL", "quick"), ("ALTER TABLE users ALTER COLUMN name TYPE text", "quick when it was varchar"),
        ("CREATE INDEX CONCURRENTLY ...", "others go on writing; look afterwards whether the index is valid"), ("INSERT INTO ...", "locks only its own rows")]


def statements():
    rules = program("developers", "migration-risk-check", "migration_check").RULES
    assert len(rules) == len(SQL)
    means = {"DATA": "something is gone afterwards", "FAIL": "ends with an error when there are rows already", "LOCK": "others have to wait",
             "APP": "the app that is still working uses the old name or value"}
    parts = ["# Statements of PostgreSQL migrations\n", "Names of tables and columns are examples.\n"]
    for kind, text in means.items():
        parts += [f"## {kind}: {text}\n", table(["Statement", "What happens", "Safer way"],
                                             [(f"`{sql}`", why, better) for sql, (k, _, why, better) in zip(SQL, rules) if k == kind])]
    parts += ["`CONCURRENTLY` between `BEGIN` and `COMMIT` is a FAIL too: it does not work inside a transaction. Move it into a file of its own.\n",
              "## Fine\n", table(["Statement", "Why"], [(f"`{a}`", b) for a, b in FINE])]
    return "\n".join(parts)


# --- shop: break-even


def percent(x, places=0):
    """7.0 becomes 7%, 33.333 with one place 33.3%."""
    t = f"{x:.{places}f}"
    return (t.rstrip("0").rstrip(".") if "." in t else t) + "%"


def discounts():
    margins, off, up = (10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80), (5, 10, 15, 20, 25, 30, 40, 50), (2, 5, 10, 15, 20, 25)
    parts = [
        "# Margins, discounts and price rises\n",
        "Margin = what is left of the price after the cost of the unit, divided by the price. For a margin between two lines take the formula under the table.\n",
        "## More sales needed after a discount\n",
        "To earn the same as before, so many more units have to be sold.\n",
        table(["Margin", *(f"{d}% off" for d in off)], [(f"{m}%", *(percent(d / (m - d) * 100) + " more" if m > d else "never" for d in off)) for m in margins]),
        "Formula: discount ÷ (margin - discount), both in percent. \"never\": each sale earns nothing or loses money.\n",
        "## Sales that may be lost after a price rise\n",
        "If fewer units than this are lost, the shop earns more than before.\n",
        table(["Margin", *(f"{d}% up" for d in up)], [(f"{m}%", *(percent(d / (m + d) * 100) for d in up)) for m in margins]),
        "Formula: rise ÷ (margin + rise), both in percent.\n",
        "## Markup and margin\n",
        "The markup is counted on the cost, the margin on the price. Many quarrels come from mixing them up.\n",
        table(["Markup on the cost", "Margin of the price"], [(f"{k}%", percent(k / (100 + k) * 100, 1)) for k in (10, 15, 20, 25, 30, 40, 50, 60, 75, 80, 100, 120, 150, 200, 300)]),
        "Formula: markup ÷ (100 + markup). The other way: margin ÷ (100 - margin).\n",
    ]
    return "\n".join(parts)


# --- shop: invoice-writing

LANGUAGES = dict(x.split(" ", 1) for x in """en English|ar Arabic|bn Bengali|cs Czech|da Danish|de German|el Greek|es Spanish|fa Persian|fi Finnish|fil Filipino|fr French|he Hebrew|hi Hindi|hu Hungarian|id Indonesian|it Italian|ja Japanese|ko Korean|ms Malay|nl Dutch|no Norwegian|pl Polish|pt Portuguese|ro Romanian|ru Russian|sv Swedish|sw Swahili|th Thai|tr Turkish|uk Ukrainian|ur Urdu|vi Vietnamese|zh Chinese, simplified|zh-Hant Chinese, traditional""".split("|"))


def words():
    m = program("small-shop", "invoice-maker", "make_invoice")
    assert set(LANGUAGES) == set(m.WORDS)
    groups = {"Kind of paper and dates": "invoice quote receipt number date due", "People and lines": "from to description qty price discount amount", "Sums and notes": "subtotal tax total paid open payment notes"}
    parts = ["# Words for invoices\n", "Search for the language; each one has a line in all three tables. The first line is English and says what the column is.\n",
             "The word for the tax is the usual one. In some countries it has a name that must be used, such as GST in India or TPS and TVQ in Quebec.\n"]
    for title, keys in groups.items():
        keys = keys.split()
        parts += [f"## {title}\n", table(["Language", *(m.WORDS["en"][k] for k in keys)], [(LANGUAGES[c], *(m.WORDS[c][k] for k in keys)) for c in LANGUAGES if c != "en"])]
    return "\n".join(parts).replace("\u200c", " ")  # Persian: a space is right too, and no sign in here is invisible


# --- shop: text-message-length


def alphabet():
    m = program("small-shop", "sms-length-check", "sms_length")
    marks = [c for c in sorted(m.GSM) if not c.isalnum() and c not in " \n\r"]
    accents, greek = [c for c in sorted(m.GSM) if c.isalpha() and ord(c) > 127 and ord(c) < 900], [c for c in sorted(m.GSM) if ord(c) > 900]
    seen = {c: w for c, w in m.SWAP.items() if c.isprintable() and not c.isspace() and c != "`"}
    marks_out, letters = {c: w for c, w in seen.items() if not c.isalpha() or c == "\u02bc"}, {c: w for c, w in seen.items() if c.isalpha() and c != "\u02bc"}
    by_word = {}
    for c, w in marks_out.items():
        by_word.setdefault(w, []).append(c)
    return "\n".join([
        "# The small alphabet of the SMS\n",
        "Its name is GSM 03.38. Everything in the first four lines counts once.\n",
        "- Letters and digits: A to Z, a to z, 0 to 9",
        "- Marks: " + " ".join(marks) + ", the space and the line break",
        "- Letters with accents: " + " ".join(accents),
        "- Greek capitals: " + " ".join(greek) + ". Alpha, Beta and the others that look like Latin letters are written with the Latin letter.",
        "- Counted twice: " + " ".join(sorted(x for x in m.TWICE if x.isprintable())) + "\n",
        "Not in it, although many expect it: á í ó ú, â ê ô, ã õ, ë ï, ç, ł, ş ğ ı, đ, and all emoji.\n",
        "## Replacements without a loss\n",
        table(["Sign", "Write"], [(" ".join(cs), w) for w, cs in by_word.items()] + [("fixed, narrow or thin space, tab", "a normal space"), ("signs without width, direction marks", "nothing"), ("backtick", "'")]),
        "## Letters: ask the user first\n",
        "Letters with an accent lose it: š becomes s, ộ becomes o. Greek small letters become capitals.\n",
        table(["Letter", "Write"], letters.items()),
    ])


# --- home: loan-costs


def payments():
    m = program("everyday-life", "loan-planner", "loan")
    D = m.Decimal
    rates, years, flat, months = (2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 18, 20, 25, 30), (1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30), (2, 3, 4, 5, 6, 7, 8, 10, 12, 15), (12, 24, 36, 48, 60, 72, 84)

    def true(rate, n):
        amount = D(1000)
        return m.true_rate(amount, [(amount + amount * D(rate) / 100 * D(n) / 12) / n] * n) * 1200
    return "\n".join([
        "# What a loan costs\n",
        "## Payment every month for each 1,000\n",
        "Fixed rate, equal payments, interest counted every month. Example: 6% for 10 years is " + f"{m.level_payment(D(1000), D(6) / 1200, 120):.3f}" + " for each 1,000.\n",
        table(["Years", *(f"{r}%" for r in rates)], [(y, *(f"{m.level_payment(D(1000), D(r) / 1200, y * 12):.3f}" for r in rates)) for y in years]),
        "Other times: payment = 1,000 × r ÷ (1 - 1 ÷ (1 + r)^n), where r is the yearly rate ÷ 1,200 and n the number of months.\n",
        "## The true yearly rate of a flat rate\n",
        "Without fees. Compare this number with the rate of other offers.\n",
        table(["Flat rate", *(f"{n} months" for n in months)], [(f"{r}%", *(f"{true(r, n):.2f}%" for n in months)) for r in flat]),
    ])


# --- desk: split-test, sample-size


def visitors():
    m = program("office", "ab-test-judge", "ab_test")
    rates, rises = (1, 2, 3, 5, 10, 20, 30), (10, 20, 30, 50, 100)
    return "\n".join([
        "# Visitors that a split test needs\n",
        "For **each** of the two versions. With so many, a real rise of this size is noticed 80 times out of 100, and luck is taken for a rise 5 times out of 100.\n",
        table(["Buyers today", *(f"{r}% more buyers" for r in rises)], [(f"{p}%", *(f"{m.sample(p / 100, p * (100 + r) / 10000, 80, 95):,}" for r in rises)) for p in rates]),
        "\"20% more buyers\" means from 5% to 6%, not from 5% to 25%.\n",
        "For other numbers: 16 × m × (100 - m) ÷ d², where m is the middle of the two rates in percent and d their difference in points. From 5% to 6%:"
        "\n16 × 5.5 × 94.5 ÷ 1 = 8,316. That is close enough for planning.\n",
    ])


def samples():
    m = program("study", "pilot-size-planner", "pilot_size")
    bad = range(6)
    heads = ["none bad", "1 bad", *(f"{b} bad" for b in bad[2:])]
    return "\n".join([
        "# How many people, and what is proven\n",
        "All numbers with 95% confidence.\n",
        "## 1. People needed to prove a rate\n",
        table(["At least so many good", *heads], [(f"{r}%", *(f"{m.people_needed(r / 100, b):,}" for b in bad)) for r in (50, 60, 70, 75, 80, 85, 90, 95, 97, 99)]),
        "\"1 bad\" means: so many people when one bad result is allowed. The number of the bad ones is chosen before the start.\n",
        "## 2. What a test has proven\n",
        "The true rate is at least this, rounded down.\n",
        table(["People tested", *heads], [(n, *(f"{int(m.proven_rate(n - b, n) * 100 + 1e-9)}%" for b in bad)) for n in (8, 10, 12, 15, 20, 25, 30, 40, 50, 60, 80, 100, 150, 200)]),
        "## 3. How exact a survey is\n",
        "Plus or minus so many points, for people who were chosen by chance.\n",
        table(["Answers", "share near 50%", "near 20% or 80%", "near 10% or 90%"],
              [(f"{n:,}", *(f"{196 * math.sqrt(s * (1 - s) / n):.1f}" for s in (0.5, 0.2, 0.1))) for n in (50, 100, 200, 300, 400, 500, 1000, 1500, 2000, 5000)]),
        "Four times as many answers make it twice as exact. The size of the country plays hardly any part.\n",
    ])


# --- pages: broken-tables


def misread(text, read="cp1252", written="utf-8"):
    """What a program shows when it reads the bytes of a text with the wrong encoding. Signs that nobody would see are written as words."""
    out = ""
    for b in text.encode(written):
        c = bytes([b]).decode(read, errors="ignore")
        out += c if c and c not in "\u00a0\u00ad" else " and a space" if c == "\u00a0" else " and a sign that is not shown"
    return out


OLD = {"Western Europe": ("cp1252", ""), "Central Europe: Polish, Czech, Slovak, Hungarian, Romanian, Croatian": ("cp1250", "ł ą ę ś ż č ř ě ő ű"), "Cyrillic: Russian, Ukrainian, Bulgarian, Serbian": ("cp1251", "Привет"),
       "Greek": ("cp1253", "Καλημέρα"), "Turkish": ("cp1254", "ş ğ ı İ"), "Hebrew": ("cp1255", "שלום"), "Arabic, Persian, Urdu": ("cp1256", "مرحبا"), "Baltic: Lithuanian, Latvian, Estonian": ("cp1257", "ą č ė į ų ā ē ī"),
       "Vietnamese": ("cp1258", "đ ơ ư"), "Thai": ("cp874", "สวัสดี"), "Japanese": ("cp932", "日本"), "Chinese, simplified": ("gb18030", "中文"), "Korean": ("cp949", "한국"), "Chinese, traditional": ("cp950", "中文")}
CODES = {"cp1252": "1252", "cp1250": "1250", "cp1251": "1251", "cp1253": "1253", "cp1254": "1254", "cp1255": "1255", "cp1256": "1256", "cp1257": "1257", "cp1258": "1258", "cp874": "874", "cp932": "932 (Shift-JIS)",
         "gb18030": "54936 (GB18030), also 936 (GB2312)", "cp949": "949", "cp950": "950 (Big5)"}


def letters():
    each = lambda chars: [(c, misread(c)) for c in chars]
    half = lambda pairs: [(*a, *b) for a, b in zip(pairs[: (len(pairs) + 1) // 2], pairs[(len(pairs) + 1) // 2:] + [("", "")])]
    accents = each("áàâäãåæçéèêëíìîïñóòôöõøúùûüýßœąćęłńśźżčďěňřšťůžőűășțşğıÅÄÖÜØÉÇÑŠŽŁ")
    marks = each("’‘“„–—…•€£°½«»×™©®")
    scripts = (("Ø Ù Ú Û", "Arabic, Persian, Urdu"), ("Ð Ñ", "Russian, Ukrainian and other Cyrillic"), ("Î Ï", "Greek"), ("×", "Hebrew"), ("à¤ à¥", "Hindi, Marathi, Nepali"), ("à¦ à§", "Bengali"), ("à¸ à¹", "Thai"),
               ("ã with a second sign and a third", "Japanese kana"), ("ä å æ ç è é with a second sign and a third", "Chinese, also Japanese kanji"), ("ê ë ì í with a second sign and a third", "Korean"), ("áº á»", "Vietnamese"), ("ðŸ", "emoji"))
    return "\n".join([
        "# Damaged letters and what they were\n",
        "## The file is UTF-8 and was read as an old Western encoding\n",
        "Nothing is lost as long as nobody saved it: open it again as UTF-8. Otherwise each group can be put back with this list.\n",
        table(["Letter", "What is shown", "Letter", "What is shown"], half(accents)),
        table(["Mark", "What is shown", "Mark", "What is shown"], half(marks)),
        "Three signs at the very beginning of the file, ï»¿, are only its mark for UTF-8.\n",
        "Many of these in a row mean another script:\n",
        table(["Signs that come again and again", "The text is"], scripts),
        "## The file is in an old encoding\n",
        "Read as UTF-8 it shows \ufffd for each letter that is not English. Read as Western it shows the letters of the last column. Open it again with the number of its language.\n",
        table(["Language of the text", "Number in the list of Excel", "Written", "Shown as Western"], [(k, CODES[c], w, "" if c == "cp1252" or not w else misread(w, written=c)) for k, (c, w) in OLD.items()]),
        "In very old files from DOS the number can also be 437 (United States) or 850 (Western Europe): then ä is shown as „ and é as ‚.\n",
    ])


# --- pages: readable-colors, brand-colors


def contrast():
    m = program("video-design", "color-contrast-fixer", "contrast")
    white, black = (255, 255, 255), (0, 0, 0)
    down = lambda x: f"{math.floor(x * 100) / 100:.2f}"
    pairs = """red #ff0000|dark red #b91c1c|orange #ff8800|amber #ffb300|yellow #ffdd00|lime #84cc16|green #16a34a|dark green #166534|teal #0d9488|turquoise #40e0d0|sky blue #38bdf8|blue #2563eb|navy #1e3a8a|violet #7c3aed
purple #a21caf|pink #ec4899|brown #92400e|light gray #d1d5db|gray #9ca3af|middle gray #6b7280|dark gray #374151""".replace("\n", "|").split("|")
    rows_ = []
    for x in pairs:
        name, c = x.rsplit(" ", 1)
        rgb = m.parse(c)
        fixed = lambda back: "passes" if m.ratio(rgb, back) >= 4.5 else m.tohex(m.repair(rgb, back, 4.5))
        rows_.append((name, f"`{c}`", down(m.ratio(rgb, white)), fixed(white), down(m.ratio(rgb, black)), fixed(black)))
    grays = [(f"`#{v:02x}{v:02x}{v:02x}`", down(m.ratio((v,) * 3, white)), down(m.ratio((v,) * 3, black))) for v in (0x33, 0x4d, 0x59, 0x66, 0x70, 0x76, 0x77, 0x80, 0x8c, 0x94, 0x95, 0x99, 0xa6, 0xb3, 0xcc, 0xe6)]
    return "\n".join([
        "# Numbers for contrast\n",
        "## Light of a color part\n",
        "Each color part has two signs, such as `8a`: the line is the first sign and the column the second. `8a` gives " + f"{m.linear(0x8a / 255):.4f}" + ".\n",
        table(["", *(f"_{x:x}" for x in range(16))], [(f"{a:x}_", *(f"{m.linear((a * 16 + b) / 255):.4f}" for b in range(16))) for a in range(16)]),
        "## Grays\n",
        "`#767676` is the lightest gray that passes as normal text on white, and `#949494` as large text.\n",
        table(["Gray", "on white", "on black"], grays),
        "## Often used colors\n",
        "The repaired color has the same hue and reaches 4.5.\n",
        table(["Name", "Color", "on white", "for text on white", "on black", "for text on black"], rows_),
    ])


HUES = {"red": 0, "orange": 24, "amber": 38, "yellow": 50, "lime": 85, "green": 140, "teal": 172, "cyan": 190, "blue": 217, "indigo": 240, "violet": 265, "purple": 290, "pink": 335}


def scales():
    m = program("video-design", "brand-palette-maker", "palette")
    down = lambda x: f"{math.floor(x * 10) / 10:.1f}"
    steps, light, dark = [], [], []
    for name, hue in HUES.items():
        brand = tuple(round(v * 255) for v in colorsys.hls_to_rgb(hue / 360, 0.42, 0.8))
        scale, home = m.scale(brand)
        themes = m.roles(scale, home)
        steps.append((name, f"{hue}°", *(m.tohex(scale[s])[1:] for s in sorted(scale))))
        for rows_, r in ((light, themes["light"]), (dark, themes["dark"])):
            rows_.append((name, *(m.tohex(r[k])[1:] for k in ("primary", "on-primary", "soft", "on-soft", "link")),
                          down(m.ratio(r["primary"], r["on-primary"])), down(m.ratio(r["on-soft"], r["soft"])), down(m.ratio(r["link"], r["background"]))))
    head = ["Color", "primary", "on-primary", "soft", "on-soft", "link", "contrast: button", "soft area", "link"]
    return "\n".join([
        "# Ready color scales\n",
        "All colors without the `#`. Hue is the first number of HSL: red 0, yellow 60, green 120, cyan 180, blue 240, magenta 300. Take the row whose hue is nearest to the brand color.\n",
        "## Steps from light to dark\n",
        table(["Color", "Hue", *(str(s) for s in m.STEPS)], steps),
        "## Roles on a white page\n",
        table(head, light),
        "## Roles on a dark page, `#111418`\n",
        table(head, dark),
        "Every contrast here is at least 4.5, so all of these pairs are readable as normal text.\n",
    ])


# --- pages: video-file-size

LIMITS, MINUTES = ("10MB", "16MB", "25MB", "50MB", "100MB", "200MB", "500MB", "1GB", "2GB"), (0.5, 1, 2, 3, 5, 10, 15, 20, 30, 45, 60, 90, 120)


def sizes():
    m = program("video-design", "video-size-planner", "video_size")
    clock = lambda x: f"{int(x)}:{int(x % 1 * 60):02}"

    def fits(limit, minutes, sound=128):
        """The same steps as in the program: what is left for the picture, and the largest picture that it is enough for."""
        k = int(m.size(limit) * 8 * 0.98 / (minutes * 60) / 1000 - sound)
        if k < 50:
            return k, 0, 0
        each = lambda h: k * 1000 / (h * h * 1920 / 1080 * 30)
        h = next((x for x in m.HEIGHTS if x <= 1080 and each(x) >= 0.045), 240)
        return k, h, each(h)

    def cell(limit, minutes):
        k, h, q = fits(limit, minutes)
        return "too long" if k < 50 else f"{h}p" if q >= 0.08 else f"{h}p soft" if q >= 0.045 else f"{h}p poor"
    need = lambda h, q: math.ceil(q * h * h * 1920 / 1080 * 30 / 1000 / 50) * 50
    return "\n".join([
        "# Sizes of videos\n",
        "For 30 frames a second, a wide picture (16:9), H.264 and sound with 128 kbit/s.\n",
        "## What fits under a limit\n",
        "\"soft\": fine for talks and screens, soft in fast scenes. \"poor\": blocks can be seen. \"too long\": it cannot work.\n",
        table(["Length", *(x.replace("MB", " MB").replace("GB", " GB") for x in LIMITS)], [(clock(x), *(cell(y, x) for y in LIMITS)) for x in MINUTES]),
        "## Bitrate for the picture, in kbit/s\n",
        table(["Length", *(x.replace("MB", " MB").replace("GB", " GB") for x in LIMITS)], [(clock(x), *(f"{fits(y, x)[0]:,}" if fits(y, x)[0] >= 50 else "" for y in LIMITS)) for x in MINUTES]),
        "Formula: limit in MB × 8,000 × 0.98 ÷ seconds - 128. The 0.98 leaves a little room.\n",
        "## Bitrate that a picture needs\n",
        table(["Picture", "enough for talks and screens", "good, also for movement"], [(f"{h}p", f"{need(h, 0.045):,}", f"{need(h, 0.08):,}") for h in m.HEIGHTS]),
        "With 60 frames a second up to twice as much is needed, with 24 or 25 a fifth less. H.265 and AV1 need clearly less, often a third, but older devices cannot play them.\n",
    ])


def tables():
    return {
        "directory/deploy/skills/invisible-characters/references/signs.md": signs(),
        "directory/deploy/skills/migration-locks/references/statements.md": statements(),
        "directory/shop/skills/break-even/references/discounts.md": discounts(),
        "directory/shop/skills/invoice-writing/references/words.md": words(),
        "directory/shop/skills/text-message-length/references/alphabet.md": alphabet(),
        "directory/home/skills/loan-costs/references/payments.md": payments(),
        "directory/desk/skills/split-test/references/visitors.md": visitors(),
        "directory/desk/skills/sample-size/references/tables.md": samples(),
        "directory/pages/skills/broken-tables/references/letters.md": letters(),
        "directory/pages/skills/readable-colors/references/contrast.md": contrast(),
        "directory/pages/skills/brand-colors/references/scales.md": scales(),
        "directory/pages/skills/video-file-size/references/sizes.md": sizes(),
    }


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for name, text in tables().items():
        (ROOT / name).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / name).write_text(text, encoding="utf-8")
        print(name, len(text))
