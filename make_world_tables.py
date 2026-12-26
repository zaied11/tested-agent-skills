#!/usr/bin/env python3
"""Rebuild the tables of the text edition for every country in directory/world/.

  python make_world_tables.py        needs: pip install babel==2.19.0 tzdata==2026.6

The tables come from the time zone database, the Unicode CLDR data in babel, and the programs in plugins/.
"""
import importlib.util
import re
import unicodedata
import zoneinfo
from datetime import date, datetime, timedelta, timezone
from importlib import metadata, resources
from pathlib import Path

import tzdata

zoneinfo.reset_tzpath(to=[])  # the package tzdata, not the data of this computer
ZoneInfo = zoneinfo.ZoneInfo
ROOT = Path(__file__).resolve().parent
OUT = "directory/world/skills/"
UTC = timezone.utc
YEARS = (2027, 2028)
# parts of countries with several time zones; "most" where a small part has another time
PARTS = {
    "America/New_York": "Connecticut, Delaware, Washington DC, Florida (most), Georgia (USA), Kentucky (most), Maine, Maryland, Massachusetts, Michigan (most), New Hampshire, New Jersey, New York State, North Carolina, Ohio, Pennsylvania, Rhode Island, South Carolina, Vermont, Virginia, West Virginia",
    "America/Indiana/Indianapolis": "Indiana (most)",
    "America/Chicago": "Alabama, Arkansas, Illinois, Iowa, Kansas (most), Louisiana, Minnesota, Mississippi, Missouri, Nebraska (most), North Dakota (most), Oklahoma, South Dakota (most), Tennessee (most), Texas (most), Wisconsin, Pensacola",
    "America/Denver": "Colorado, Montana, New Mexico, Utah, Wyoming, Idaho (most), El Paso", "America/Phoenix": "Arizona (most)", "America/Los_Angeles": "California, Nevada (most), Oregon (most), Washington State",
    "America/Anchorage": "Alaska (most)", "Pacific/Honolulu": "Hawaii",
    "America/Toronto": "Ontario (most), Quebec (most), Ottawa, Montreal", "America/Winnipeg": "Manitoba", "America/Regina": "Saskatchewan (most)", "America/Edmonton": "Alberta, Northwest Territories", "America/Vancouver": "British Columbia (most)",
    "America/Whitehorse": "Yukon", "America/Iqaluit": "Nunavut (east)", "America/Rankin_Inlet": "Nunavut (center)", "America/Cambridge_Bay": "Nunavut (west)", "America/Goose_Bay": "Labrador (most)", "America/Halifax": "Nova Scotia, Prince Edward Island", "America/Moncton": "New Brunswick", "America/St_Johns": "Newfoundland",
    "America/Mexico_City": "Mexico (most)", "America/Cancun": "Quintana Roo", "America/Hermosillo": "Sonora", "America/Mazatlan": "Sinaloa, Nayarit, Baja California Sur", "America/Tijuana": "Baja California", "America/Chihuahua": "Chihuahua (most)", "Pacific/Kiritimati": "Line Islands (Kiribati)", "Pacific/Chuuk": "Yap",
    "America/Sao_Paulo": "Brazil (most), Brasilia, Rio de Janeiro, Minas Gerais, Parana, Santa Catarina, Rio Grande do Sul, Goias", "America/Manaus": "Amazonas (most)", "America/Cuiaba": "Mato Grosso", "America/Campo_Grande": "Mato Grosso do Sul",
    "America/Rio_Branco": "Acre", "America/Noronha": "Fernando de Noronha",
    "Australia/Sydney": "New South Wales, Canberra", "Australia/Melbourne": "Victoria", "Australia/Hobart": "Tasmania", "Australia/Brisbane": "Queensland", "Australia/Adelaide": "South Australia", "Australia/Darwin": "Northern Territory", "Australia/Perth": "Western Australia",
    "Asia/Jakarta": "Java, Sumatra", "Asia/Makassar": "Bali, Sulawesi, Lombok", "Asia/Jayapura": "Papua, Maluku",
    "Asia/Krasnoyarsk": "Kemerovo", "Asia/Irkutsk": "Ulan-Ude", "Europe/Samara": "Izhevsk, Saratov", "Europe/Moscow": "Saint Petersburg, Sochi, Kazan",
    "Africa/Kinshasa": "Kinshasa", "Africa/Lubumbashi": "Goma, Bukavu, Kisangani", "Atlantic/Canary": "Canary Islands", "Atlantic/Azores": "Azores", "Pacific/Easter": "Easter Island", "Pacific/Chatham": "Chatham Islands", "America/Nuuk": "Greenland (most)",
}
RULES = {"Europe/Berlin": "Europe", "America/New_York": "North America", "Australia/Sydney": "Southeast Australia", "Pacific/Auckland": "New Zealand", "America/Santiago": "Chile", "Africa/Cairo": "Egypt", "Asia/Jerusalem": "Israel",
         "Asia/Gaza": "Palestine", "Asia/Beirut": "Lebanon", "America/Havana": "Cuba", "Australia/Lord_Howe": "Lord Howe Island"}


def load(skill, script):
    [path] = ROOT.glob(f"plugins/*/skills/{skill}/scripts/{script}.py") if skill else [ROOT / "shared" / f"{script}.py"]
    spec = importlib.util.spec_from_file_location(script, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def row(*cells):
    return "| " + " | ".join(map(str, cells)) + " |"


def table(head, rows):
    return "\n".join([row(*head), "|" + "---|" * len(head), *(row(*r) for r in rows)])


def plain(text):
    return "".join(c for c in unicodedata.normalize("NFKD", text).casefold() if c.isalnum())


def offset(delta):
    minutes = round(delta.total_seconds() / 60)
    return f"{'-' if minutes < 0 else '+'}{abs(minutes) // 60:02}:{abs(minutes) % 60:02}"


def changes(name, first, last):
    """[(moment in UTC, offset before, offset after)] between two moments."""
    zone, out, t = ZoneInfo(name), [], first
    at = lambda x: x.astimezone(zone).utcoffset()
    while t < last:
        n = t + timedelta(hours=12)
        if at(n) != at(t):
            low, high = t, n
            while high - low > timedelta(minutes=1):
                middle = low + timedelta(minutes=(high - low) // timedelta(minutes=2))
                low, high = (middle, high) if at(middle) == at(t) else (low, middle)
            out.append((high, at(t), at(high)))
        t = n
    return out


def zones():
    """{zone: names of cities, countries and parts of countries} and {zone: the country, when all of it has one time}"""
    names, of, whole = {}, {}, {}
    for line in (resources.files("tzdata") / "zoneinfo" / "zone.tab").read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or "Antarctica" in line:
            continue
        code, _, z = line.split("\t")[:3]
        of.setdefault(code, []).append(z)
        if not re.match("America/(Indiana/(?!Indianapolis)|North_Dakota/|Kentucky/Monticello)", z):  # small places that share their name with others
            names[z] = [z.split("/")[-1].replace("_", " ")]
    [places] = ROOT.glob("plugins/*/skills/meeting-time-finder/scripts/places.txt")
    for line in places.read_text(encoding="utf-8").splitlines():
        z, _, rest = line.partition(": ")
        names.setdefault(z, []).extend(x.replace("_", " ") for x in rest.split() if x not in ("Portland_Oregon", "Ho_Chi_Minh"))
    for z, rest in PARTS.items():
        names.setdefault(z, []).extend(rest.split(", "))
    from babel import Locale
    english, known = Locale("en").territories, {}
    for code, its in of.items():
        if len({clock(z, known) for z in its}) == 1:  # one time in the whole country
            whole[its[0]] = ({"GE": "Georgia (country)", "MM": "Myanmar", "HK": "Hong Kong", "MO": "Macao", "PS": "Palestine", "SH": "Saint Helena", "TF": "French Southern Territories"}.get(code, english[code].replace("St. ", "Saint ").replace("’", "'")))
            names[its[0]].append(whole[its[0]])
    names["America/Argentina/San_Juan"] = ["San Juan (Argentina)"]
    names["America/Puerto_Rico"] = ["San Juan (Puerto Rico)" if n == "San Juan" else n for n in names["America/Puerto_Rico"]]
    return names, whole


def clock(name, known):
    """(offset in January, offset in July, rule) of a zone in the first of the years."""
    return (*(offset(datetime(YEARS[0], month, 1, 12, tzinfo=UTC).astimezone(ZoneInfo(name)).utcoffset()) for month in (1, 7)), rule_of(name, known))


def rule_of(name, known):
    """The name of the rule by which a zone changes its clocks, or None."""
    moments = changes(name, datetime(YEARS[0], 1, 1, tzinfo=UTC), datetime(YEARS[1] + 1, 1, 1, tzinfo=UTC))
    if not moments:
        return None
    own = tuple((t + before).replace(tzinfo=None) for t, before, _ in moments)
    utc = tuple(t for t, *_ in moments)
    for example, title in RULES.items():
        if example not in known:
            m = changes(example, datetime(YEARS[0], 1, 1, tzinfo=UTC), datetime(YEARS[1] + 1, 1, 1, tzinfo=UTC))
            known[example] = (tuple((t + b).replace(tzinfo=None) for t, b, _ in m), tuple(t for t, *_ in m))
        if utc == known[example][1] or own == known[example][0]:
            return title
    raise SystemExit(f"no rule for {name}: {own}")


def apart():
    """The weeks in which only one of Europe and North America has changed its clocks."""
    out = []
    for y in YEARS:
        europe, america = ([t for t, *_ in changes(z, datetime(y, 1, 1, tzinfo=UTC), datetime(y + 1, 1, 1, tzinfo=UTC))] for z in ("Europe/Berlin", "America/New_York"))
        out += [f"from {a.day} {a:%B} to {b.day} {b:%B} {y}" for a, b in (sorted(p) for p in zip(europe, america))]
    return ", ".join(out[:-1]) + " and " + out[-1]


def time_zones():
    """The files on offsets and clock changes."""
    groups, known, new = {}, {}, {}
    places, whole = zones()
    show = lambda y, z: [offset(datetime(y, month, 1, 12, tzinfo=UTC).astimezone(ZoneInfo(z)).utcoffset()) for month in (1, 7)]
    for z, names in places.items():
        *at, rule = clock(z, known)
        old = show(YEARS[0] - 2, z)
        groups.setdefault((*at, rule), []).extend(names)
        if old != at:
            new.setdefault((*old, *at, rule), []).extend([whole[z]] if z in whole else PARTS[z].split(", ") if z in PARTS else [])
    lines = []
    for (january, july, rule), names in sorted(groups.items(), key=lambda g: (float(g[0][0].replace(":", ".")), g[0][1])):
        unique = {plain(n): n for n in reversed(names)}
        unique = {k: n for k, n in unique.items() if plain(n + " most") not in unique}
        head = f"{january} all year" if not rule else f"{july} until 7 November {YEARS[0]}, then {show(YEARS[1], 'America/Havana')[0]} in January, {july} in July, rule Cuba" if rule == "Cuba" else f"{january} in January, {july} in July, rule {rule}"
        lines.append(f"- **{head}**: " + ", ".join(sorted(unique.values(), key=plain)))
    version = f"Time zone database {tzdata.IANA_VERSION}"
    out = {OUT + "time-zones/references/time-zones.md": (
        f"# Offsets from UTC, {YEARS[0]} and {YEARS[1]}\n\n{version}. They also hold from 26 December 2026. A line gives the offset, then the places. Two offsets mean that the clocks\n"
        "change; `clock-changes.md` has the days. \"Most\" means that a small part of the region has another time.\n\n" + "\n".join(lines) + "\n")}
    day = lambda t: f"{t:%a} {t.day} {t:%B}"
    rows = []
    for example, rule in RULES.items():
        cells, summer = [], show(YEARS[0], example)[1]
        for y in YEARS:
            found = {}
            for moment, before, after in changes(example, datetime(y, 1, 1, tzinfo=UTC), datetime(y + 1, 1, 1, tzinfo=UTC)):
                found[offset(after)] = (moment + before).replace(tzinfo=None)
            to_july = next((t for o, t in found.items() if o == summer), None)
            to_january = next((t for o, t in found.items() if o != summer), None)
            cells += [f"{day(t)} {t:%H:%M}" if t else "no change" for t in (to_july, to_january)]
        rows.append((rule, example.split("/")[-1].replace("_", " "), *cells))
    y = YEARS[0]
    text = (f"# Clock changes, {YEARS[0]} and {YEARS[1]}\n\n{version}. The day and time are what the clocks in the named city show at the moment of the change. From the first moment on the offset\n"
            "for July holds, from the second on the offset for January. South of the equator the January offset is the summer time.\n\n"
            + table(("Rule", "City", *(f"{y}: {k} offset from" for y in YEARS for k in ("July", "January"))), rows)
            + "\n\n- **Europe**: everywhere at the same moment, 01:00 UTC. So it is 01:00 in Lisbon and London, 02:00 in Berlin and 03:00 in Athens.\n"
              "- **North America**: in each zone at 02:00 by its own clock, so New York changes three hours before Los Angeles.\n"
              "- **Southeast Australia** and **New Zealand**: in each zone at the same time by its own clock.\n"
              f"\nBetween places in Europe and North America that both change their clocks, the distance is an hour less than usual {apart()}.\n"
              "\n## New since 2025\n\nThese places have other rules than in 2025. Older knowledge is wrong for them.\n\n"
            + table(("Place", "2025", str(y)), [(", ".join(sorted(names)), f"{a} in January, {b} in July" if a != b else f"{a} all year",
                                                "see the rule Cuba" if rule == "Cuba" else f"{c} all year" if c == d else f"{c} in January, {d} in July") for (a, b, c, d, rule), names in new.items()]) + "\n")
    out[OUT + "time-zones/references/clock-changes.md"] = text
    return out


def countries():
    """How each country writes numbers and dates, from the Unicode CLDR data in babel."""
    from babel import Locale, UnknownLocaleError
    from babel.core import get_global
    from babel.dates import format_date
    from babel.numbers import format_compact_decimal, format_decimal, get_currency_precision, get_territory_currencies
    english, source = Locale("en"), f"Unicode CLDR, taken from babel {metadata.version('babel')}"
    clean = lambda x: re.sub("[\u200e\u200f\u061c]", "", x).replace("\u00a0", " ").replace("\u202f", " ")
    rows, day = [], date(2027, 12, 31)
    for code, languages in sorted(get_global("territory_languages").items(), key=lambda x: plain(english.territories.get(x[0], x[0]))):
        if len(code) != 2 or code not in english.territories:
            continue
        spoken = sorted((x for x in languages.items() if x[1]["official_status"] in ("official", "de_facto_official")), key=lambda x: -x[1]["population_percent"])
        ways = {}
        for i, (language, about) in enumerate(spoken):
            if i and (about["population_percent"] < 10 or len(ways) == 3):
                continue
            try:
                here = Locale.parse(f"{language}_{code}")
            except (UnknownLocaleError, ValueError):
                continue
            short = re.sub("(?<!y)yy(?!y)", "y", here.date_formats["short"].pattern)
            apart = "1{0}234{0}567".format(here.number_symbols["latn"]["group"])  # babel loses the sign when it is an apostrophe
            number, own = (clean(format_decimal(1234567.89, locale=here, numbering_system=n).replace("1234567", apart)) for n in ("latn", "default"))
            names = ways.setdefault((number + (f" or {own}" if own != number else ""), clean(format_date(day, short, locale=here))), [])
            names += [n for n in [english.languages.get(here.language, here.language)] if n not in names]
        money = [c for c in get_territory_currencies(code, day) if (code, c) != ("BT", "INR")]
        money = ["EUR"] if code == "BG" else money  # since 1 January 2026
        for i, ((number, written), names) in enumerate(ways.items()):
            rows.append((english.territories[code] if not i else "", ", ".join(names), number, written, ", ".join(f"{c} {get_currency_precision(c)}" for c in money) if not i else ""))
    text = (f"# How countries write numbers, dates and money\n\n{source}. Each line shows the number 1234567.89 (one million and so on, with 89 hundredths) and the day 31 December 2027.\n"
            "A country with several ways of writing has several lines. The digit after a currency is the usual number of decimals. A gap in a number is\n"
            "a space at which the line must not break.\n\n" + table(("Country", "Language", "Number", "Date", "Currency"), rows) + "\n")
    big = []
    for language in "en es fr de it pt pt_PT nl pl cs hu ro ru uk el tr ar fa he hi bn ur id ms vi th fil sw sv da nb fi zh ja ko".split():
        here = Locale.parse(language)
        kinds = here.compact_decimal_formats["long" if "long" in here.compact_decimal_formats and here.compact_decimal_formats["long"] else "short"]
        name = lambda size: re.sub("^0 (?!0)", "", clean(str((kinds.get("one") or kinds["other"]).get(size, kinds["other"][size]).pattern)).split(";")[0].strip())
        big.append((english.languages[here.language] + (" (Portugal)" if language == "pt_PT" else " (Brazil)" if language == "pt" else ""), name("1000000000"), name("1000000000000")))
    short = []
    for language, name in (("en", "English"), ("en_IN", "English in India"), ("es_MX", "Spanish, America"), ("es", "Spanish, Spain"), ("pt", "Portuguese, Brazil"), ("pt_PT", "Portuguese, Portugal"), *((x, "") for x in
                           "fr de it nl pl cs sk hu ro bg ru uk el tr sv nb da fi ar fa ur hi bn id ms vi zh ja ko".split())):
        cells = [clean(format_compact_decimal(5 * 10 ** n, format_type="short", locale=language)) for n in (3, 6, 9, 12)]
        short.append((name or english.languages[language], *cells))
    folder = OUT + "numbers-dates-money/references/"
    return {folder + "countries.md": text,
            folder + "large-numbers.md": f"# Large numbers\n\n{source}.\n\n## Names\n\nZeros stand for digits before the word: with `00 खरब` a trillion is 10 खरब, with `0兆` it is 1兆.\n\n"
            + table(("Language", "1,000,000,000", "1,000,000,000,000"), big)
            + "\n\n## Short forms\n\nHow the numbers 5,000, 5,000,000, 5,000,000,000 and 5,000,000,000,000 are shortened.\n\n"
            + table(("Language", "5 thousand", "5 million", "5 thousand million", "5 million million"), short)
            + "\n\nThe same letters mean different numbers:\n\n"
              "- **mil** is a thousand in Spanish and Portuguese, but **mil.** is a million in Czech, Slovak and Romanian.\n"
              "- **M** is a million in most languages and a thousand million in Indonesian. In older English finance texts M is a thousand and MM a million, and in Chile\n"
              "  M$ is a thousand pesos and MM$ a million.\n"
              "- **B** is a thousand million in English, a thousand in Turkish (bin) and a million million in Spanish.\n"
              "- **bn** is a thousand million in English, but a million million in Swedish, like **bln** in Italian, Dutch and Polish.\n"
              "- **T** is a million million in English and a thousand million in Vietnamese (tỷ).\n"
              "- **Tsd.** is a thousand in German.\n"
              "- **lakh** (L) is 100,000 and **crore** (Cr) 10,000,000 in India, Pakistan, Bangladesh and Nepal: 1,00,000 and 1,00,00,000.\n"
              "- **万**, 萬, 만 is 10,000 and **亿**, 億, 억 is 100,000,000 in Chinese, Japanese and Korean.\n"
              "\nIf the document does not say which one is meant, look for a total that settles it, or name the reading you took.\n"}


def calendars():
    """Digits of other scripts, and years of other calendars."""
    m = load("", "figures")
    scripts = {"Arabic": (0x660, "Egypt, Iraq, Sudan, Saudi Arabia and others"), "Persian and Urdu": (0x6F0, "Iran, Afghanistan, Pakistan"), "Devanagari": (0x966, "Hindi, Marathi, Nepali"), "Bengali": (0x9E6, "Bangladesh, West Bengal"),
               "Gurmukhi": (0xA66, "Punjab"), "Gujarati": (0xAE6, "Gujarat"), "Odia": (0xB66, "Odisha"), "Tamil": (0xBE6, "Tamil Nadu"), "Telugu": (0xC66, "Andhra Pradesh, Telangana"), "Kannada": (0xCE6, "Karnataka"), "Malayalam": (0xD66, "Kerala"),
               "Thai": (0xE50, "Thailand"), "Lao": (0xED0, "Laos"), "Tibetan": (0xF20, "Tibet, Bhutan"), "Burmese": (0x1040, "Myanmar"), "Khmer": (0x17E0, "Cambodia"), "Full width": (0xFF10, "Japan, China, Korea")}
    digits = table(("Script", *range(10), "Used in"), [(name, *(chr(start + i) for i in range(10)), where) for name, (start, where) in scripts.items()])
    months = "Farvardin Ordibehesht Khordad Tir Mordad Shahrivar Mehr Aban Azar Dey Bahman Esfand".split()
    iran = []
    for y in range(1404, 1412):
        firsts = [m.dates([f"{y}/{k:02}/01"])[0][0] for k in range(1, 13)]
        iran.append((y, *(f"{d:%Y-%m-%d}" for d in firsts)))
    folder = OUT + "numbers-dates-money/references/"
    return {folder + "digits-and-calendars.md": "# Digits and calendars\n\n## Digits of other scripts\n\n" + digits + "\n\nChinese and Japanese also write numbers with 〇一二三四五六七八九, 十 (10), 百 (100), 千 (1,000), 万 or 萬 (10,000) and 亿, 億 (100,000,000).\n\n"
            "## Years of other calendars\n\n"
            + table(("Written", "Where", "Year in the common calendar"), [
                ("2570, พ.ศ. 2570", "Thailand (Buddhist)", "minus 543: 2027"), ("116, 民國116年", "Taiwan", "plus 1911: 2027"), ("令和9年, R9", "Japan, since 1 May 2019 (Reiwa)", "plus 2018: 2027"),
                ("平成31年, H31", "Japan, 8 January 1989 to 30 April 2019 (Heisei)", "plus 1988: 2019"), ("昭和64年, S64", "Japan, 25 December 1926 to 7 January 1989 (Showa)", "plus 1925: 1989"),
                ("2019 in Ethiopia", "Ethiopia; the year begins on 11 September, or on 12 September before a leap year", "plus 7 until 31 December, plus 8 after it: 2026, 2027"),
                ("2083 in Nepal", "Nepal (Bikram Sambat); the year begins in the middle of April", "minus 57 until 31 December, minus 56 after it: 2026, 2027. Its months need a table of their own"),
                ("5787, תשפ״ז", "Hebrew calendar; the year begins in September or October", "minus 3761 until 31 December, minus 3760 after it: 2026, 2027. Its months need a table of their own"),
                ("1405, 1406", "Iran, Afghanistan (solar)", "see the table below"), ("1448, 1449", "Islamic lunar calendar; a year is about eleven days shorter", "2026 to 2028; it needs a table of its own")])
            + "\n\nMonths and days stay the same in Thailand, Taiwan and Japan. The first year of a Japanese era is also written 元年. In Cambodia, Myanmar and Sri Lanka\nthe Buddhist year is one higher from April or May on: minus 544.\n\n"
            "## First day of each month in Iran\n\n" + table(("Year", *months), iran)
            + "\n\nThe day is the first day of the month plus the day minus 1. In Afghanistan the months have other names (Hamal, Sawr, Jawza, Saratan, Asad, Sunbula, Mizan,\nAqrab, Qaws, Jadi, Dalw, Hut) and the same days.\n"}


# grams in one US cup of 236.6 ml, spooned in and leveled
GRAMS = {"wheat flour": 125, "wholemeal flour": 120, "semolina": 167, "corn starch": 128, "ground almonds": 96, "cocoa powder": 85, "rolled oats": 85, "white sugar": 200, "brown sugar, pressed in": 215, "powdered sugar": 120, "table salt": 288,
         "rice, raw": 185, "lentils, dry": 192, "butter": 227, "oil": 218, "honey": 340, "milk": 244, "yogurt": 245, "water": 237}


def kitchen():
    """Weights of a cup, the oven, and pans."""
    grams = lambda ml, g: g * ml / 236.6
    nice = lambda x: f"{round(x / 5) * 5}" if x >= 100 else f"{round(x)}" if x >= 10 else f"{round(x * 2) / 2:g}"
    weights = [(name, g, *(nice(grams(ml, g)) for ml in (250, 200, 15, 5))) for name, g in GRAMS.items()]
    gas = {275: "1", 300: "2", 325: "3", 350: "4", 375: "5", 400: "6", 425: "7", 450: "8", 475: "9"}
    oven = [(c, c - 20, f, gas.get(f, "1/2" if f == 250 else "")) for f, c in ((250, 120), (275, 140), (300, 150), (325, 160), (350, 180), (375, 190), (400, 200), (425, 220), (450, 230), (475, 245), (500, 260))]
    size = load("recipe-scaler", "scale").area
    rounds = [(f"{d} cm", f"{d / 2.54:.1f}".rstrip("0").rstrip("."), round(size(str(d)))) for d in (15, 16, 18, 20, 22, 23, 24, 25, 26, 28, 30, 32)]
    others = [(name, round(size(cm))) for name, cm in (("15 x 15 cm", "15x15"), ("20 x 20 cm (8 x 8 inches)", "20x20"), ("23 x 23 cm (9 x 9 inches)", "23x23"), ("20 x 30 cm", "20x30"), ("23 x 33 cm (9 x 13 inches)", "23x33"),
                                                       ("25 x 35 cm", "25x35"), ("30 x 40 cm", "30x40"), ("loaf 11 x 21 cm (4.5 x 8.5 inches)", "11x21"), ("loaf 10 x 30 cm", "10x30"))]
    return {OUT + "cooking-measures/references/weights-oven-pans.md": "# Weights, oven and pans\n\n## Weight of a cup and a spoon, in grams\n\nSpooned in and leveled with a knife, not pressed, unless the line says so. Sources differ: a US cup of flour is 120 to 142 g depending on how it is filled.\nIn the other cups values above 100 are rounded to 5 g.\n\n"
            + table(("Ingredient", "US cup, 237 ml", "Cup of 250 ml", "Cup of 200 ml", "Tablespoon, 15 ml", "Teaspoon, 5 ml"), weights)
            + "\n\nBaking powder and baking soda weigh about 5 g a teaspoon, dry yeast 3 to 4 g. For another volume: grams in the 200 ml cup, divided by 200, times the milliliters.\n\n"
            "## Oven\n\n" + table(("°C", "°C with fan", "°F", "Gas mark (UK)"), oven)
            + "\n\nExact: °F = °C x 1.8 + 32, then to the nearest 25. French recipes count in \"thermostat\": the number times 30 is °C, so th. 6 is 180 °C. Without a number, a\nmoderate or medium oven is 180 °C, a low one 140 to 150 °C, a hot one 200 to 220 °C.\n\n"
            "## Pans: area in cm²\n\n" + table(("Round", "Inches", "Area"), rounds) + "\n\n" + table(("Other form", "Area"), others)
            + "\n\nAmounts for the new pan = area of the new pan divided by area of the old one, when the cake is to be as high as before.\n"}


def paper():
    """Paper and photo sizes with the pixels they need."""
    sizes = load("print-size-check", "print_size").PAPER
    names = {"letter": "Letter", "legal": "Legal", "tabloid": "Tabloid, Ledger", "executive": "Executive", "l": "L (Japan), 3R", "2l": "2L (Japan), 5R", "kg": "KG (Japan), 4R, 4 x 6 inches", "hagaki": "postcard, Japan (hagaki)",
             "business-card": "business card, Europe", "us-business-card": "business card, USA"}
    more = {"photo 9 x 13 cm": (9, 13), "photo 10 x 15 cm": (10, 15), "photo 13 x 18 cm": (13, 18), "photo 20 x 30 cm": (20, 30), "8R, 8 x 10 inches": (20.32, 25.4), "S8R, 8 x 12 inches": (20.32, 30.48), "poster 50 x 70 cm": (50, 70),
            "poster 24 x 36 inches": (60.96, 91.44), "business card, Japan": (9.1, 5.5), "business card, China": (9.0, 5.4), "business card, Australia, Scandinavia": (9.0, 5.5), "business card, Russia, Hungary, Israel": (9.0, 5.0), "envelope C4": (22.9, 32.4), "envelope C5": (16.2, 22.9), "envelope C6": (11.4, 16.2), "envelope DL": (11.0, 22.0), "envelope no. 10, USA": (10.48, 24.13)}
    rows = []
    for key, (w, h) in {**{k: v for k, v in sizes.items() if k != "ledger"}, **more}.items():
        title = names.get(key, key if key in more else key.upper().replace("JIS-", "") + (" (Japan, JIS)" if "jis" in key else " (ISO)" if key[0] == "b" else ""))
        rows.append((title, f"{w * 10:g} x {h * 10:g}", f"{w / 2.54:.2f} x {h / 2.54:.2f}", *(f"{round(w / 2.54 * dpi)} x {round(h / 2.54 * dpi)}" for dpi in (300, 200, 150))))
    lost = lambda a, b: f"{100 * (1 - min(a, b) / max(a, b)):.0f} %"
    pictures = {"3:2 (cameras)": 3 / 2, "4:3 (phones)": 4 / 3, "16:9 (wide)": 16 / 9, "1:1 (square)": 1, "5:4": 5 / 4}
    papers = {"A sizes, B sizes": 2 ** 0.5, "Letter": 11 / 8.5, "10 x 15 cm, 20 x 30 cm": 1.5, "13 x 18 cm": 18 / 13, "9 x 13 cm": 13 / 9, "8 x 10 inches": 1.25, "50 x 70 cm": 1.4}
    return {OUT + "paper-and-photo-sizes/references/sizes.md": "# Paper and photo sizes\n\n## Sizes\n\nWidth x height, upright. The pixels are what a sharp print needs: 300 per inch for things held in the hand, 200 is still good, 150 is enough\nfor a poster seen from more than a meter away.\n\n"
            + table(("Name", "Millimeters", "Inches", "Pixels at 300", "at 200", "at 150"), rows)
            + "\n\nFor any other size: pixels = centimeters / 2.54 x 300.\n\n## How much of a picture is cut off\n\nWhen the picture fills the paper completely, both upright or both lying.\n\n"
            + table(("Picture", *papers), [(name, *(lost(p, q) for q in papers.values())) for name, p in pictures.items()]) + "\n"}


def banks():
    """The form of the IBAN in every country."""
    from babel import Locale
    english, rows = Locale("en").territories, []
    for entry in load("iban-check", "iban").REGISTRY.split():
        code, length, spec = entry.split(":")
        form = f"{code[:2]}kk" + "".join(k * int(n) for n, k in re.findall(r"(\d+)([nac])", spec))
        rows.append((english[code[:2]] + (" *" if "*" in code else ""), int(length), " ".join(form[i:i + 4] for i in range(0, len(form), 4))))
    rows.sort(key=lambda r: plain(r[0]))
    return {OUT + "bank-details/references/iban-by-country.md": "# IBAN of every country that uses it\n\nk check digit, n digit, a capital letter, c letter or digit. The first two letters are fixed. A star marks countries that use such numbers without being in the\n"
            "official registry, so some banks abroad refuse them.\n\n" + table(("Country", "Characters", "Form"), rows) + "\n"}


def subtitles():
    """Reading speed and length of a line in each script."""
    m = load("subtitle-fixer", "fix_srt")
    names = {"\u3040": "Japanese", "\u3400": "Chinese", "\uac00": "Korean", "\u0e00": "Thai", "\u0900": "Hindi, Marathi, Nepali"}
    rows = [("Latin, Cyrillic, Greek, Arabic, Hebrew and other alphabets", 20, 42)] + [(names[letters[1]], speed, line) for letters, speed, line in reversed(m.PACE)]
    seconds = (1, 1.5, 2, 2.5, 3, 4, 5, 6, 7)
    return {OUT + "subtitle-limits/references/limits.md": "# Limits of subtitles\n\n## By writing\n\n" + table(("Writing", "Characters a second", "Characters in a line", "Characters in two lines"), [(*r, 2 * r[2]) for r in rows])
            + "\n\n## Longest text for a time on the screen\n\nCharacters with spaces and punctuation, both lines together, never more than two full lines.\n\n"
            + table(("Writing", *(f"{x} s" for x in seconds)), [(name, *(min(int(speed * x), 2 * line) for x in seconds)) for name, speed, line in rows])
            + f"\n\n## Times\n\n- shortest: {m.SHORT / 1000:g} seconds\n- longest: {m.LONG / 1000:g} seconds\n- pause between two subtitles: at least {m.GAP / 1000:g} seconds, which is one picture of a film\n"}


def tables():
    """{file: text} for every generated file."""
    return {**time_zones(), **countries(), **calendars(), **kitchen(), **paper(), **banks(), **subtitles()}


if __name__ == "__main__":
    for name, text in tables().items():
        (ROOT / name).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / name).write_text(text, encoding="utf-8")
        print(f"{len(text.encode()):7,} {name}")
