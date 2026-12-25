import pytest
from conftest import SKILLS
from test_everyday import load

FULL = "{n, plural, zero{لا ملفات} one{ملف} two{ملفان} few{{n} ملفات} many{{n} ملفًا} other{{n} ملف}}"


@pytest.mark.parametrize("code, kinds", [
    ("Padding(padding: EdgeInsets.only(left: 8))", ["padding"]),
    ("Padding(padding: EdgeInsets.fromLTRB(1, 2, 3, 4))", ["padding-ltrb"]),
    ("Align(alignment: Alignment.topRight)", ["alignment"]),
    ("Text(s, textAlign: TextAlign.left)", ["text-align"]),
    ("final s = 'a ${f(TextAlign.left, '}')} b';", ["text-align"]),
    ("Padding(padding: EdgeInsets.only(left: 8, right: 8))", []),
    ("Padding(padding: EdgeInsets.fromLTRB(1, 2, 1, 4))", []),
    ("LinearGradient(begin: Alignment.centerLeft)", []),
    ("Align(alignment: isRtl ? Alignment.centerRight : Alignment.centerLeft)", []),
    ("// TextAlign.left\n/* a /* TextAlign.left */ b */", []),
    ("final s = 'TextAlign.left'; final r = r'\\'; final t = '''TextAlign.left'''; ", []),
])
def test_rtl(code, kinds):
    assert [f["kind"] for f in load("flutter-rtl-check/scripts/flutter_rtl_check.py").check(code)] == kinds


def test_rtl_example():
    code = (SKILLS / "flutter-rtl-check" / "examples" / "product_card.dart").read_text(encoding="utf-8")
    assert [f["line"] for f in load("flutter-rtl-check/scripts/flutter_rtl_check.py").check(code)] == [14, 15, 16, 17]


def test_plurals():
    check = load("arabic-plural-check/scripts/arabic_plural_check.py").check
    assert check({"k": FULL}) == []
    assert check({"k": FULL.replace("one{", "=1{").replace("two{", "=2{")}) == []
    found = check({"a": {"b": "لديك {n, plural, one{ملف} other{{n} ملفات}} و {m, plural, other{# يوم}}"}})
    assert [(f["key"], f["missing"]) for f in found] == [("a.b", ["two", "few", "many"]), ("a.b", ["one", "two", "few", "many"])]
    assert found[0]["people_read"] == {2: "2 ملفات", 5: "5 ملفات", 11: "11 ملفات"}
    found = check({"item_one": "منتج", "item_two": "منتجان", "item_other": "{{count}} منتج"})
    assert found == [{"key": "item", "missing": ["few", "many"], "people_read": {5: "5 منتج", 11: "11 منتج"}}]


@pytest.mark.parametrize("a, b", [("أحمد", "احمد"), ("النَّظّارَة", "النظاره"), ("مصطفى", "مصطفي"), ("شيء", "شئ"),
                                  ("سـاعة", "ساعه"), ("مقاس ٤٢", "مقاس 42"), ("  iPhone  برو ", "iphone برو")])
def test_fold(a, b):
    fold = load("arabic-search-fold/scripts/arabic_fold.py").fold
    assert fold(a) == fold(b)


def test_zatca():
    read = load("zatca-qr-reader/scripts/zatca_qr_read.py").read
    sample = ("ARVCb2JzIEJhc2VtZW50IFJlY29yZHMCDzEwMDAyNTkwNjcwMDAwMwMUMjAyMi0wNC0yNVQxNTozMDowMFoECjIxMDAxMDAuOTkF"
              "CTMxNTAxNS4xNQ==")
    assert read(sample) == [(1, "Bobs Basement Records"), (2, "100025906700003"), (3, "2022-04-25T15:30:00Z"),
                            (4, "2100100.99"), (5, "315015.15")]
    assert [read(x) for x in ("", "مرحبا", "aGVsbG8=", sample[:40])] == [None] * 4


def test_pilot():
    pilot = load("pilot-size-planner/scripts/pilot_size.py")
    assert [pilot.people_needed(0.90, m) for m in range(4)] == [29, 46, 61, 76]
    assert pilot.people_needed(0.95, 0) == 59 and pilot.proven_rate(10, 10) == pytest.approx(0.05 ** 0.1)
    assert pilot.proven_rate(29, 29) >= 0.90 > pilot.proven_rate(28, 28)
