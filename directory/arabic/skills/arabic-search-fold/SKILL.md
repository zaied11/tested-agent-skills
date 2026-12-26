---
name: arabic-search-fold
description: "Adds a small function that makes Arabic search ignore hamza, ة/ه, ى/ي, vowel marks and digit style, in TypeScript or Python. Use when searching for احمد does not find أحمد."
---

# Arabic search fold

People type احمد, the database holds أحمد, and the search finds nothing. The `fold` function gives both the same spelling
before they are compared.

## Steps

1. Look at how the project searches now, and show the problem with the user's own words.
2. Add the function below in the language of the project.
3. Fold both sides of the comparison, the query and the stored text.
4. For a database, store the folded name in its own column when a record is saved, and search that column.
5. Always display the original text.
6. Add a test with the pairs at the end of this page. Both words of a pair must give the same result.

For another language write the same function and use the same pairs.

## TypeScript or JavaScript

```ts
const FROM = 'أإآٱىئؤة٠١٢٣٤٥٦٧٨٩';
const TO = 'ااااييوه0123456789';

/** One spelling for Arabic words. For matching only; always show people the original text. */
export function fold(text: string): string {
  return text
    .replace(/[\u0621\u0640\u064B-\u065F\u0670]/g, '') // lone hamza, tatweel, vowel marks
    .replace(/[أإآٱىئؤة٠-٩]/g, (c) => TO[FROM.indexOf(c)])
    .toLowerCase()
    .replace(/\s+/g, ' ')
    .trim();
}
```

## Python

```python
import re

_MAP = str.maketrans("أإآٱىئؤة٠١٢٣٤٥٦٧٨٩", "ااااييوه0123456789")
_DROP = re.compile("[\u0621\u0640\u064B-\u065F\u0670]")  # lone hamza, tatweel, vowel marks


def fold(text: str) -> str:
    """One spelling for Arabic words. For matching only; always show people the original text."""
    return " ".join(_DROP.sub("", text).translate(_MAP).lower().split())
```

## Pairs for the test

| In the database | What people type |
|---|---|
| أحمد | احمد |
| النَّظّارَة | النظاره |
| مصطفى | مصطفي |
| شيء | شئ |
| سـاعة | ساعه |
| مقاس ٤٢ | مقاس 42 |

## Limits

It compares whole phrases. It does not ignore ال, match نظارة with نظارات, search words in any order, or read letters pasted from
PDFs or Persian keyboards.
