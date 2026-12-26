---
name: vocabulary-miner
description: "Finds the words worth learning in a text, article or subtitle file in about 50 languages, most useful first, each with a real example sentence, and skips very common words and words the learner knows. Use for language learning."
---

# Vocabulary miner

`scripts/mine_words.py` counts words in a text the learner cares about and lists the new ones by how often they come up.
It recognizes the language by itself. Python 3.9+, no packages except for the three languages below.

## Steps

1. Take a text in the language being learned: a text file, subtitles (`.srt`, `.vtt`), an e-book (`.epub`), Word, a saved web
   page or a PDF. For the learner's known words keep one file, `known.txt`, with one word per line.
2. Run `python scripts/mine_words.py film.srt --known known.txt --top 30`.
3. For each word give the meaning **in the example sentence** in the learner's language, not a list of dictionary
   meanings. Give the dictionary form too: *went* belongs to *go*, *ходил* to *ходить*. Drop names and words the learner
   is unlikely to meet again.
4. Offer 10 to 15 words at a time. Ask which ones they knew already and add those to `known.txt`.
5. For cards add `--cards cards.txt`: it writes each example sentence with a gap as the question and the word as the
   answer. Add the meaning to each line, then pass the file to the flashcard-builder skill. `--out words.xlsx` saves the
   list as a table.

Chinese, Japanese and Thai do not separate words. For these the script needs a word splitter: `pip install jieba`,
`pip install janome` or `pip install pythainlp`. It says which one is missing.

Reading is comfortable when about 95% of the words are known. The script prints that share, so use it to judge whether the
text has the right level.

## Limits

Forms such as *walk, walked, walking* are joined for English only. In other languages each form counts by itself, so the
share of known words comes out lower in languages with many endings, such as Finnish, Turkish or Russian. Two languages
mixed in one file are counted as one.
