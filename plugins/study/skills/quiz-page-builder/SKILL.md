---
name: quiz-page-builder
description: "Makes a multiple-choice quiz as one web page that marks itself, works offline and on phones, with buttons in 35 languages, and as a sheet to print with the answers. Use for teachers, trainers and self-study."
---

# Quiz page builder

You write the questions; `scripts/build_quiz.py` checks them and builds a single HTML file. Python 3.9+, no packages.

## Steps

1. Write a table (Excel or CSV) with the columns `question, correct, wrong1, wrong2, wrong3, explanation`, or take the
   user's own. Two wrong answers are enough.
2. Write good wrong answers: mistakes a real learner makes, about as long as the right answer, never "all of the above".
   The explanation says why the right answer is right.
3. Run `python scripts/build_quiz.py quiz.csv -o quiz.html --title "Chapter 3" --lang es` with the language of the
   questions. It sets the buttons and the direction of the page. `--help` lists the languages that are ready.
   - `--paper paper.html` adds the same quiz for printing, with the answers on the last page.
4. For any other language translate the five texts of the page and give them in this order:
   `python scripts/build_quiz.py quiz.csv --lang cy --words "Gwirio|Eto|yn gywir|Ateb cywir:|Atebwch bob cwestiwn yn gyntaf."`
5. Fix what the script reports: repeated answers, or right answers that stand out because they are the longest.
6. Check every fact against the user's material before handing over the page. Tell them it opens by double click and can
   be shared as a file.

The answers are inside the page, so it is for practice, not for a graded exam. It stores and sends nothing.
