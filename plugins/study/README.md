# Tested Study Tools

For students, teachers and people who learn alone, in any language. Claude writes and explains, and small programs
plan the days, count the words, match the citations and build the files.

## Skills

- **flashcard-builder**: Flashcards for Anki, or as one page for your phone
- **study-planner**: A day-by-day plan with reviews, up to the exam
- **vocabulary-miner**: The words worth learning from a film or text you like, in about 50 languages
- **quiz-page-builder**: A quiz as one web page that marks itself, in any language
- **citation-checker**: Sources that are missing, unused or have the wrong year, in about 40 languages
- **pilot-size-planner**: How many testers it takes to prove a success rate

## Try asking

- "Turn these notes into flashcards for Anki."
- "What are the 15 most useful new words in this French film?"
- "Make a quiz page in Spanish from this chapter that my students can open on their phones."
- "Do all citations in this paper appear in the reference list?"

## How it works

Every skill is a page of instructions and a small Python program. Claude reads the instructions, prepares your text or file,
runs the program and explains the result. You can read all of it: nothing is compiled or hidden.

## What it runs, sends and stores

- It runs its own Python programs, and `pdftotext` for a PDF if that is installed. They need Python 3.9 or later and no packages, unless it says so below.
- It sends nothing. The programs make no network connections, and nothing is collected.
- It reads only the files you name, and writes a new file only when the task needs one. Your original stays as it is.
- `vocabulary-miner` needs a word splitter for three languages that do not separate words: `pip install jieba` for Chinese, `janome` for Japanese, `pythainlp` for Thai.

## Good to know

- Quiz pages hold their answers, so use them for practice and not for graded exams.

## If something goes wrong

- `python` is not found: use `python3`, or install Python 3.9 or later.
- Letters look wrong in a result: the file is in an old encoding that was guessed wrong. Save it as .xlsx or as CSV UTF-8.
- A PDF needs `pdftotext` or `pip install pypdf`, an old .xls file `pip install xlrd`. The programs say so when it comes up.
- Anything else: [open an issue](https://github.com/zaied11/tested-agent-skills/issues/new) and paste the message. Leave out private data. To report a security
  problem, write only that you found one, and you will get a private way to send the details.

## Install in Claude Code

```
/plugin install tested-study-tools --marketplace zaied11/tested-agent-skills
```

## License

MIT. This is independent work, not affiliated with Anthropic. "Tested" means tested by the author: the tests are in the
[repository](https://github.com/zaied11/tested-agent-skills).
