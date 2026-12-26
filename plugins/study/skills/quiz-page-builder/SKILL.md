---
name: quiz-page-builder
description: "Makes a multiple-choice quiz as one web page that marks itself, works offline and on phones, and supports right-to-left languages. Use for teachers, trainers and self-study, or لصنع اختبار اختيار من متعدد."
---

# Quiz page builder

You write the questions; `scripts/build_quiz.py` checks them and builds a single HTML file. Python 3.9+, no packages.

## Steps

1. Write a CSV with the columns `question, correct, wrong1, wrong2, wrong3, explanation`. Two wrong answers are enough.
2. Write good wrong answers: mistakes a real learner makes, about as long as the right answer, never "all of the above".
   The explanation says why the right answer is right.
3. Run `python scripts/build_quiz.py quiz.csv -o quiz.html --title "Chapter 3"`. Add `--lang ar` for Arabic buttons and a
   right-to-left page.
4. Fix what the script reports: repeated answers, or right answers that stand out because they are the longest.
5. Check every fact against the user's material before handing over the page. Tell them it opens by double click and can
   be shared as a file.

The answers are inside the page, so it is for practice, not for a graded exam. It stores and sends nothing.
