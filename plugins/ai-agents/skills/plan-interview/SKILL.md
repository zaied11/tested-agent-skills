---
name: plan-interview
description: "Asks the questions a plan still leaves open, with advice for each, and keeps the answers in a file that survives the conversation. Use before starting a business, event, trip, app or any larger project, or when the user says ask me first."
---

# Plan interview

A plan fails at the question nobody asked, or at an answer that was changed and never thought through. `scripts/plan.py` keeps questions, answers and what
depends on what, in one readable file. It says what can be asked now, and what has to be asked again after a change. Python 3.9+, no packages.

## Steps

1. Read what the user has written already. Look up facts yourself, such as prices, rules and files; ask only for decisions. Then begin:
   `python scripts/plan.py plan.md new "Open a coffee shop"`
2. Collect the questions, those that decide most first. `references/topics.md` lists what people forget, for eight kinds of plans. One line for each:
   `python scripts/plan.py plan.md ask place "Where?" --advice "Near the station: 4,000 people pass every day" --why "decides rent and guests"`
   `python scripts/plan.py plan.md ask rent "What may the rent be?" --after place --advice "1,200 a month"`
3. Run `python scripts/plan.py plan.md`. Ask the user only what stands under "ask now", two to four questions at a time, in their language and in plain
   words. Add your advice with its reason to each, so that "yes" is a full answer. Then wait.
4. Write every answer down at once: `python scripts/plan.py plan.md answer place "Market street"`
   When an answer changes, it names the later answers that rested on it. Ask those again; do not assume that they still hold.
5. Take what stands under "does not fit" seriously: parts that cost more than the budget, a day that is over, an answer such as "soon" that nobody can check.
   Name it openly, also when the user likes the idea.
6. New questions come up on the way. Add them, and take out what no longer matters: `python scripts/plan.py plan.md drop rent`
7. Stop when nothing is open, or when the user says it is enough. Then write down what stays open and what you assume instead.
8. Show the result: `python scripts/plan.py plan.md page plan.html` makes a page to print or send. Begin the work only after the user agrees to it.

## In a later conversation

Ask for the file, run step 3 and go on where you stopped. Nothing has to be told twice.

## Limits

It compares numbers with the same unit, dates and dependencies; whether the plan is wise is for you and the user to judge. Vague words are recognized in
fourteen languages. For law, tax and health the answer comes from somebody who may give it in that country.
