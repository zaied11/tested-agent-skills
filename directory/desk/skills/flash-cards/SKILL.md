---
name: flash-cards
description: "Turns notes into flash cards that can really be learned: one fact for each card, exact questions, short answers, and a text that Anki and other apps can read. Finds cards that are too long or have two answers. Use before an exam or for vocabulary."
---

# Flash cards

A bad card is learned by its look: one remembers the shape of the question and not the fact. A good card asks for one thing that can be right or wrong.

## Steps

1. Ask for the notes, the exam, and the language of the cards. Take only what the notes say. If something in them looks wrong, ask, and do not correct it in silence.
2. Write five cards first and show them. Go on when the user likes the style.
3. Write the rest by the rules below.
4. Go through all cards with the table of faults.
5. Give the cards as a table, or as text for an app.
6. Suggest a number a day: 10 to 20 new cards, and the old ones before the new ones.

## Rules

- One fact for each card. "Name the five causes" becomes five cards.
- Ask for something exact: "In which year", "What happens to X when Y rises", "Which organ".
- An answer has at most 15 words, better three.
- For a word in a foreign language write a short sentence with it. For Chinese and Japanese add the reading: 学校 (がっこう).
- Numbers only when the number matters. Dates get a hint about the time.
- A picture or a formula gets a card of its own.

| Fault | Example | Better |
|---|---|---|
| two facts | When and where did it happen? | two cards |
| yes or no | Is water densest at 4 °C? | At which temperature is water densest? |
| many right answers | What is important about the liver? | Which organ makes bile? |
| a list as the answer | Name the noble gases. | one card for each gap: "helium, neon, ?, krypton" |
| the question gives the answer away | What does the pulmonary artery carry to the lungs? | Which vessel carries blood from the heart to the lungs? |
| nobody knows what is meant | What did he do in 1969? | Who was the first person on the Moon? |

## Text for Anki

The signs between question, answer and tags are tabs, not spaces. The first four lines tell the app how to read the file.

```
#separator:tab
#html:false
#columns:Front	Back	Tags
#tags column:3
What year did the first modern Olympic Games take place?	1896	history olympics
Which city hosted the first modern Olympic Games?	Athens	history olympics
```

The user saves it as a text file and opens it in Anki with File, Import. For other apps a table with two columns is enough.

## Example

The note: "The first modern Olympic Games took place in Athens in 1896, with 241 athletes from 14 countries."

| Question | Answer |
|---|---|
| In which year did the first modern Olympic Games take place? | 1896 |
| Which city hosted the first modern Olympic Games? | Athens |
| From how many countries did the athletes of the 1896 Olympic Games come? | 14 |

The number of the athletes stays out: hardly any exam asks for it. If the user needs it, it gets a card of its own.

## Limits

Cards are good for facts and words. For understanding, proofs and texts other ways are better: explain it to somebody, or solve old exam papers.
