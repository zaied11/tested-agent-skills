---
name: skill-review
description: "Reviews a skill before it is shared: the fields at the top, the description that decides whether it is used, spelling of paths, missing files, length. Use when a skill is never used, is refused by an upload, or before publishing one."
---

# Skill review

Most broken skills fail silently: Claude just never uses them. Check the rules first, then whether the skill helps.

## Rules that decide whether it loads

| Part | Rule |
|---|---|
| file | is called SKILL.md in exactly this spelling, saved as UTF-8 without an invisible sign (BOM) before the first line |
| top | begins with three hyphens on the very first line and ends with three hyphens |
| name | a to z, 0 to 9 and single hyphens, 64 characters at most, the same as the folder; no "claude" or "anthropic" |
| description | there, 1,024 characters at most, no `<` or `>` |
| quotes | a text with a colon and a space, or with a # after a space, needs quotes around it, or it is cut off or refused |
| spaces | no tabs at the beginning of a line; a space after the colon of each field |
| other fields | license, compatibility, metadata and allowed-tools are known everywhere; others only in some programs |
| ZIP | holds one folder with the skill in it, or SKILL.md at the top |

## Steps

1. Go through the table above. Each fault here means that the skill does not load or is refused.
2. Read the description alone, without the rest, as Claude does. Does it say what the skill does, and when to use it, in words that people really type?
   A good form: "Checks …, … and …. Use when …, … or …." Under 260 characters, no praise, no "I" and no "you".
3. Look up every path in the text: is the file there, with the same capital letters, written with `/`? A difference works on Windows and Mac and fails on
   Linux. Is there a file that nothing names? Claude will not know of it.
4. Look up each option that the text names in the code of the program: is it there? Does a program wait for the keyboard? Claude cannot type there.
5. Length: under 500 lines. Move what is needed only sometimes into own files, and say when to read them.
6. Take out what belongs to one computer: folders with a user name, drafts, private files and downloaded packages.
7. Do two skills answer to the same words? Say in both descriptions when the other one is right.
8. Prove that it helps. Write three requests a user would really send, and two that the skill must leave alone. Let the user try them in a new conversation,
   once with and once without the skill, and compare. A skill that changes nothing costs only space: advise to delete it.

## Example

`description: Helper for PDFs: extracts text` does not load, because of the colon in the middle. Better:

`description: "Takes text and tables out of PDF files, also scanned ones, and keeps the order of the columns. Use when a PDF has to become a table or a text."`

## Limits

The rules are those of the open format for skills, of Claude Code and of Claude on the web in December 2026. Whether the advice in a skill is good, only step 8 shows.
