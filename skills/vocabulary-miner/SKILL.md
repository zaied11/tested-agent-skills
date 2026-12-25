---
name: vocabulary-miner
description: "Finds the words worth learning in a text, article or subtitle file, most useful first, each with a real example sentence, and skips words the learner knows. Use for language learning or لاستخراج المفردات الجديدة من نص."
---

# Vocabulary miner

`scripts/mine_words.py` counts words in a text the learner cares about and lists the new ones by how often they come up.
Python 3.9+, no packages.

## Steps

1. Take a text or subtitle file (`.txt` or `.srt`) in the language being learned. For the learner's known words keep one
   file, `known.txt`, with one word per line.
2. Run `python scripts/mine_words.py film.srt --known known.txt --top 30`.
3. For each word give the meaning **in the example sentence** in the learner's language, not a list of dictionary
   meanings. Drop names and words the learner is unlikely to meet again.
4. Offer 10 to 15 words at a time. Ask which ones they knew already and add those to `known.txt`.
5. For cards, pass the result to the flashcard-builder skill: the example sentence with a gap as the question, the word as
   the answer.

Reading is comfortable when about 95% of the words are known. The script prints that share, so use it to judge whether the
text has the right level.

## Limits

Forms such as *walk, walked, walking* are joined for English only. For other languages each form counts by itself, and
the list of very common words to skip is English too.
