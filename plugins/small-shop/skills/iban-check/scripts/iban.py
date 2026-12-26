#!/usr/bin/env python3
"""Check whether IBANs and other bank numbers are well formed. Nothing leaves this machine.

  python iban.py "DE89 3704 0044 0532 0130 00"
  python iban.py customers.xlsx --out checked.xlsx        a list (Excel, OpenDocument or CSV), and a copy of it with the result in every row

Also: US routing numbers (9 digits), CLABE (Mexico, 18 digits), CBU and CVU (Argentina, 22 digits), IFSC (India), BIC/SWIFT codes
"""
import argparse
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from files import save, table

# country : length : structure after the check digits (n digits, a capital letters, c letters or digits)
# A star marks countries that use such numbers without being in the official registry.
REGISTRY = """
AD:24:4n4n12c AE:23:3n16n AL:28:8n16c AO*:25:21n AT:20:5n11n AX:18:3n11n AZ:28:4a20c BA:20:3n3n8n2n BE:16:3n7n2n
BF*:28:2c22n BG:22:4a4n2n8c BH:22:4a14c BI:27:5n5n11n2n BJ*:28:2c22n BL:27:5n5n11c2n BR:29:8c5n10n1c1c BY:28:4c4n16c
CF*:27:23n CG*:27:23n CH:21:5n12c CI*:28:2a22n CM*:27:23n CR:22:4n14n CV*:25:21n CY:28:3n5n16c CZ:24:4n6n10n
DE:22:8n10n DJ:27:23n DK:18:4n9n1n DO:28:4c20n DZ*:26:22n EE:20:2n2n11n1n EG:29:4n4n17n ES:24:4n4n1n1n10n
FI:18:3n11n FK:18:2a12n FO:18:4n9n1n FR:27:5n5n11c2n GA*:27:23n GB:22:4a6n8n GE:22:2a16n GF:27:5n5n11c2n
GG:22:4a6n8n GI:23:4a15c GL:18:4n9n1n GP:27:5n5n11c2n GQ*:27:23n GR:27:3n4n16c GT:28:4c20c GW*:25:2c19n HN:28:4a20n
HR:21:7n10n HU:28:3n4n1n15n1n IE:22:4a6n8n IL:23:3n3n13n IM:22:4a6n8n IQ:23:4a3n12n IR*:26:22n IS:26:4n2n6n10n
IT:27:1a5n5n12c JE:22:4a6n8n JO:30:4a4n18c KM*:27:23n KW:30:4a22c KZ:20:3n13c LB:28:4n20c LC:32:4a24c LI:21:5n12c
LT:20:5n11n LU:20:3n13c LV:21:4a13c LY:25:3n3n15n MA*:28:24n MC:27:5n5n11c2n MD:24:2c18c ME:22:3n13n2n
MF:27:5n5n11c2n MG*:27:23n MK:19:3n10c2n ML*:28:2c22n MN:20:4n12n MQ:27:5n5n11c2n MR:27:5n5n11n2n MT:31:4a5n18c
MU:30:4a2n2n12n3n3a MZ*:25:21n NC:27:5n5n11c2n NE*:28:2a22n NI:28:4a20n NL:18:4a10n NO:15:4n6n1n OM:23:3n16c
PF:27:5n5n11c2n PK:24:4a16c PL:28:8n16n PM:27:5n5n11c2n PS:29:4a21c PT:25:4n4n11n2n QA:29:4a21c RE:27:5n5n11c2n
RO:24:4a16c RS:22:3n13n2n RU:33:9n5n15c SA:24:2n18c SC:31:4a2n2n16n3a SD:18:2n12n SE:24:3n16n1n SI:19:5n8n2n
SK:24:4n6n10n SM:27:1a5n5n12c SN*:28:2a22n SO:23:4n3n12n ST:25:4n4n11n2n SV:28:4a20n TD*:27:23n TF:27:5n5n11c2n
TG*:28:2a3n5n12n2n TL:23:3n14n2n TN:24:2n3n13n2n TR:26:5n1n16c UA:29:6n19c VA:22:3n15n VG:24:4a16n WF:27:5n5n11c2n
XK:20:4n10n2n YE:30:4a4n18c YT:27:5n5n11c2n
"""
RULES = {}
for entry in REGISTRY.split():
    code, length, spec = entry.split(":")
    shape = "".join({"n": r"\d", "a": "[A-Z]", "c": "[A-Z0-9]"}[k] + "{" + n + "}" for n, k in re.findall(r"(\d+)([nac])", spec))
    RULES[code[:2]] = (int(length), re.compile(shape), "*" in code)


COUNTRIES = set("""AD AE AF AG AI AL AM AO AQ AR AS AT AU AW AX AZ BA BB BD BE BF BG BH BI BJ BL BM BN BO BQ BR BS BT BV BW BY BZ CA CC CD CF CG CH CI CK CL CM CN CO CR CU CV CW CX CY CZ DE DJ DK DM DO DZ EC EE EG EH ER ES ET FI FJ FK FM FO FR
GA GB GD GE GF GG GH GI GL GM GN GP GQ GR GS GT GU GW GY HK HM HN HR HT HU ID IE IL IM IN IO IQ IR IS IT JE JM JO JP KE KG KH KI KM KN KP KR KW KY KZ LA LB LC LI LK LR LS LT LU LV LY MA MC MD ME MF MG MH MK ML MM MN MO MP MQ MR MS MT MU MV MW MX MY MZ
NA NC NE NF NG NI NL NO NP NR NU NZ OM PA PE PF PG PH PK PL PM PN PR PS PT PW PY QA RE RO RS RU RW SA SB SC SD SE SG SH SI SJ SK SL SM SN SO SR SS ST SV SX SY SZ TC TD TF TG TH TJ TK TL TM TN TO TR TT TV TW TZ UA UG UM US UY UZ VA VC VE VG VI VN VU WF WS XK YE YT ZA ZM ZW""".split())
weigh = lambda digits, weights: sum(int(d) * w for d, w in zip(digits, weights)) % 10


def other(s):
    """(name, what is wrong, has it a check digit?) for bank numbers of countries without IBANs, or None."""
    if re.fullmatch(r"\d{9}", s):
        right = weigh(s, (3, 7, 1) * 3) == 0 and (int(s[:2]) <= 12 or 21 <= int(s[:2]) <= 32 or 61 <= int(s[:2]) <= 72 or s[:2] == "80") and int(s)
        return "US routing number", "" if right else "as a US routing number the check digit does not match, so at least one digit is wrong", True
    if re.fullmatch(r"\d{18}", s):
        right = weigh(s, (3, 7, 1) * 6) == 0
        return "CLABE, Mexico", "" if right else "as a CLABE of Mexico the check digit does not match, so at least one digit is wrong", True
    if re.fullmatch(r"\d{22}", s):
        right = weigh(s[:8], (7, 1, 3, 9, 7, 1, 3, 1)) == 0 and weigh(s[8:], (3, 9, 7, 1) * 3 + (3, 1)) == 0
        return "CBU, Argentina", "" if right else "as a CBU of Argentina the check digits do not match, so at least one digit is wrong", True
    if re.fullmatch(r"[A-Z]{4}0[A-Z0-9]{6}", s):
        return "IFSC, India", "", False
    if re.fullmatch(r"[A-Z]{6}[A-Z0-9]{2}([A-Z0-9]{3})?", s):
        return "BIC", "" if s[4:6] in COUNTRIES else f"as a BIC the letters 5 and 6 must name a country, and {s[4:6]} is none", False


def check(text):
    """The compact number and what is wrong with it ('' when it is well formed)."""
    s = "".join(str(int(c)) if c.isdecimal() else c for c in re.sub(r"[\s.\-/\u200e\u200f\u00ad]", "", text)).upper()
    s = re.sub(r"^IBAN:?", "", s)
    if found := other(s):
        return s, found[1]
    if not re.fullmatch(r"[A-Z]{2}\d{2}[A-Z0-9]+", s):
        return s, "an IBAN starts with two letters and two digits, then only letters and digits. This is no other bank number with a public rule either"
    if s[:2] not in RULES:
        return s, f"{s[:2]} is not a country that uses IBANs; ask for the local account number and the BIC"
    length, shape, _ = RULES[s[:2]]
    if len(s) != length:
        d = len(s) - length
        return s, f"{abs(d)} character{'s' if abs(d) > 1 else ''} too {'many' if d > 0 else 'few'}: {s[:2]} needs {length}, this has {len(s)}"
    if not shape.fullmatch(s[4:]):
        return s, f"a letter or digit is in the wrong place for {s[:2]}; O and 0 or I and 1 may be mixed up"
    if int("".join(str(int(c, 36)) for c in s[4:] + s[:4])) % 97 != 1:
        return s, "the check digits do not match, so at least one character is wrong"
    return s, ""


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", help="a bank number in quotes, or a file with a list")
    p.add_argument("--column", help="the column with the numbers. Found by itself when it is left out")
    p.add_argument("--out", help="write a copy of the list with the result in every row, as .xlsx or .csv")
    a = p.parse_args()
    if not os.path.exists(a.what.partition("#")[0]) and not re.search(r"\.(csv|xlsx?|ods|tsv|txt)$", a.what, re.I):
        s, wrong = check(a.what)
        print(f"WRONG: {wrong}" if wrong else f"well formed: {' '.join(s[i:i + 4] for i in range(0, len(s), 4))}")
        if (found := other(s)) and not wrong:
            print(f"kind: {found[0]}" + ("" if found[2] else ". It has no check digit, so only its form could be tested, not a typing mistake"))
        elif not wrong and RULES[s[:2]][2]:
            print(f"note: {s[:2]} is not in the official registry, so some banks refuse it")
        sys.exit(1 if wrong else 0)
    rows = table(a.what)
    if a.column:
        column = next((c for c in rows.columns if c.casefold() == a.column.casefold()), None)
    else:  # the column in which the most cells look like bank numbers
        right = {c: sum(not check(r[c])[1] for _, r in rows if r[c]) for c in rows.columns}
        column = max(right, key=lambda c: (right[c], "iban" in c.casefold()))
        column = column if right[column] or "iban" in column.casefold() else None
    if not column:
        sys.exit(f"error: no column {a.column!r}" * bool(a.column) + "error: no column holds bank numbers" * (not a.column) + f". The file has: {', '.join(rows.columns)}. Name one with --column")
    seen, bad, empty, out = {}, 0, 0, []
    for n, r in rows:
        said = "empty"
        if not r[column]:
            empty += 1
        else:
            s, wrong = check(r[column])
            said = f"WRONG: {wrong}" if wrong else f"same number as line {seen[s]}" if s in seen else "well formed"
            bad += bool(wrong)
            if said != "well formed":
                print(f"line {n}: {s[:4]}...{s[-2:]}  {wrong or said}")
            seen.setdefault(s, n)
        out.append([*r.values(), said])
    print(f"\n{len(rows)} rows, {bad} wrong, {empty} empty (column {column})")
    if a.out:
        save(a.out, [[*rows.columns, "result"], *out], "Checked", rows.mark or ",")
        print(f"saved in {a.out}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
