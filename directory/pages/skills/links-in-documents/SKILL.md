---
name: links-in-documents
description: "Checks links, headings and pictures in README files, docs and wikis: builds the right #anchor for a heading in any language, and finds wrong paths, capitals and missing files. Use before publishing on GitHub, or after a heading or a file got a new name."
---

# Links in documents

A link inside a project breaks without a sound: a heading gets a new name, a file moves, and nobody notices until a reader does.

## Steps

1. Ask for the documents and for the list of files with their folders. Without the list only the anchors can be checked: say so.
2. Collect every link and every picture: `[text](target)`, `![text](picture)`, `[text][name]` with its line `[name]: target`, and `href` or `src` in HTML.
3. Take each one apart: path, then `#anchor`.
4. Check the path, then the anchor, with the rules below.
5. Report file, line, what is wrong, and the right target. When a file was moved, change the link. When a heading was renamed, take its new anchor.
6. Addresses that begin with `https://` cannot be judged by reading. List them, so that the user can click them. Do not say that they work.

## Paths

- They start at the file in which the link stands: from `docs/setup.md` the link `more/tips.md` is `docs/more/tips.md`, and the file above is `../README.md`.
- A `/` at the beginning means the top folder of the repository on GitHub.
- **Capitals count.** `Setup.md` and `setup.md` are the same on Windows and on a Mac and two different files on GitHub.
- A space in a name is written `%20`, or the whole target stands in angle brackets: `[Plan](<my plan.md>)`.
- Nothing after a `?` belongs to the name of a file.
- A picture in a page is a link too and follows the same rules.

## Anchors on GitHub

1. Take the text of the heading without its `#` signs. Of a link in it only the text counts. The marks of bold and of code are left out.
2. Write it in small letters.
3. Take out everything that is not a letter, a digit, a space, `-` or `_`. Letters of all languages stay, with their accents. Emoji, points, commas and brackets go.
4. Every space becomes a `-`. Two spaces become two.
5. When the same anchor comes again, the second one gets `-1`, the third one `-2`.

| Heading | Anchor |
|---|---|
| `## What's new?` | `#whats-new` |
| `## 2. Setup & tests` | `#2-setup--tests` |
| `## API: get_user()` | `#api-get_user` |
| `## 🚀 Start` | `#-start` |
| `## C++ and C#` | `#c-and-c` |
| `## Über uns` | `#über-uns` |
| `## الأسئلة الشائعة` | `#الأسئلة-الشائعة` |
| `## Как установить` | `#как-установить` |
| `## 安装 与 使用` | `#安装-与-使用` |
| `## Node.js 22 (LTS)` | `#nodejs-22-lts` |

In a translated document every language has its own headings, so its links need their own anchors. The commonest fault in translated docs is a link that still
has the English one.

GitLab, Notion and the generators of websites have rules of their own, and they differ in the details. There the user opens the page and copies the link of the
heading.

## Example

Files: `README.md`, `docs/Setup.md`, `docs/faq.md`. In `docs/Setup.md` stand the headings `# Setup`, `## First steps` and `## What you need`.

| In README.md | Verdict |
|---|---|
| `[Setup](docs/setup.md)` | wrong capital: `docs/Setup.md` |
| `[Needs](docs/Setup.md#what-do-you-need)` | the heading is "What you need": `docs/Setup.md#what-you-need` |
| `[FAQ](docs/faq.md)` | right |
| `[Help](/docs/faq.md)` | right on GitHub, but a preview on the own computer may not find it; `docs/faq.md` works in both |
| `[Site](https://example.com)` | please click |

## Limits

This looks at links between files of the project. Whether the text behind a link still says what it should, only reading shows.
