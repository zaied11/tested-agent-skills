---
name: arabic-search-fold
description: "Adds a small function that makes Arabic search ignore hamza, ة/ه, ى/ي, vowel marks and digit style, in TypeScript or Python. Use when searching for احمد does not find أحمد."
---

# Arabic search fold

People type احمد, the database holds أحمد, and the search finds nothing. The `fold` function gives both the same
spelling before they are compared.

## Steps

1. Show the problem with the user's own words: `python scripts/arabic_fold.py "أحمد" "احمد"`.
2. Copy the function into the project: `assets/arabicFold.ts` for JavaScript and TypeScript, or
   `scripts/arabic_fold.py` for Python.
3. Fold both sides of the comparison:

   ```ts
   const wanted = fold(query);
   const results = products.filter((p) => fold(p.name).includes(wanted));
   ```

4. For a database, store the folded name in its own column when a record is saved, and search that column.
5. Always display the original text. Add a test with a hamza, a ة and an Arabic digit.

## Limits

It compares whole phrases. It does not ignore ال, match نظارة with نظارات, search words in any order, or read letters
pasted from PDFs or Persian keyboards. For another language, port the function and test it against the Python one.
