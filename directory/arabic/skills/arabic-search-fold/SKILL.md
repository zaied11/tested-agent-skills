---
name: arabic-search-fold
description: "Makes Arabic search in an app ignore hamza, ة/ه, ى/ي, vowel marks and digit style, with one exact table of letters and pairs to test it. Use when searching for احمد does not find أحمد."
---

# Arabic search fold

People type احمد, the database holds أحمد, and the search finds nothing. The table on this page gives both the same spelling
before they are compared. This is called folding.

## Steps

1. Look at how the project searches now, and show the problem with the user's own words.
2. Write one small function in the language of the project that changes a text exactly as the table says, from the first line to the last, and show it.
3. Fold both sides of the comparison, the words of the search and the stored text.
4. For a database, store the folded name in its own column when a record is saved, and search that column.
5. Always display the original text.
6. Write a test with the pairs at the end of this page. Both words of a pair must give the same result. You only write; the user starts the test.

## The table

| In the text | Becomes |
|---|---|
| أ إ آ ٱ | ا |
| ى ئ | ي |
| ؤ | و |
| ة | ه |
| ٠ ١ ٢ ٣ ٤ ٥ ٦ ٧ ٨ ٩ | 0 1 2 3 4 5 6 7 8 9 |
| ء standing alone, U+0621 | nothing |
| the stretching line ـ, U+0640 | nothing |
| vowel marks, U+064B to U+065F and U+0670 | nothing |
| A to Z | a to z |
| several spaces, tabs or line ends in a row | one space, and none at the beginning and the end |

Every other sign stays as it is.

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
