#!/usr/bin/env python3
"""Give Arabic words one spelling, so أحمد matches احمد and ٤٢ matches 42.

  python arabic_fold.py "أحمد" "احمد"      show the folded forms and whether they match

In code:  from arabic_fold import fold
For matching only. Always show people the original text. Python 3.9+, no packages.
"""
import re
import sys

_MAP = str.maketrans("أإآٱىئؤة٠١٢٣٤٥٦٧٨٩", "ااااييوه0123456789")
_DROP = re.compile("[\u0621\u0640\u064B-\u065F\u0670]")  # lone hamza, tatweel, vowel marks


def fold(text: str) -> str:
    return " ".join(_DROP.sub("", text).translate(_MAP).lower().split())


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    words = sys.argv[1:]
    if not words:
        sys.exit(__doc__)
    for w in words:
        print(f"{w}  ->  {fold(w)}")
    if len(words) > 1:
        print("They match." if len({fold(w) for w in words}) == 1 else "They do not match.")
