---
name: flashcard-builder
description: "Turns notes, a chapter or a word list into good flashcards in any language, checks them for common mistakes and writes a file Anki imports directly. Use for exams, vocabulary, or to remember what you read."
---

# Flashcard builder

You write the cards; `scripts/make_cards.py` finds the weak ones and writes the import file. Python 3.9+, no packages.

## Steps

1. Write the cards into a text file, one per line: `question | answer | tags`. A CSV with `front,back,tags` works too.
   Use the language of the notes, unless the user wants to practice a translation.
2. Follow these rules while writing:
   - One fact per card. "Name the five causes" becomes five cards, or one card per cause with a hint.
   - Ask for something exact: "In which year...", "What does X do when...". Avoid questions with yes or no as the answer.
   - Keep answers under 15 words, and use only what the notes say.
   - For vocabulary put the word in a short sentence. For Chinese or Japanese add the reading in brackets: 学校 (がっこう).
3. Run `python scripts/make_cards.py cards.txt -o deck.txt`. Add `--both-ways` for vocabulary, to practice both directions.
4. Fix every card the script complains about, then run it again.
5. Tell the user: in Anki choose File > Import and pick `deck.txt`. The tags are set already.

Show five cards before you write a hundred, so the user can correct the style early.
