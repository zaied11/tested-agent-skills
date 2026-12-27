---
name: page-design-check
description: "Checks the code of a website or app screen for what shuts people out, jumps or stalls, and for the marks of a generated template, with file and line. Use while designing a page, before showing it, or when a design looks like everyone else's."
---

# Page design check

Advice about good design is easy to read and easy to forget. `scripts/design_check.py` reads the finished code, HTML, CSS, JSX, Vue, Svelte or Astro, with
or without Tailwind, and names every place. Python 3.9+, no packages.

## Before you write code

1. Find out what this page is for: which person, in which situation, shall do which one thing? Ask if it is not clear.
2. Collect five facts from the real subject: its material, tools, place, words, colors. A bakery has flour, paper bags and a price board; a tax office has forms.
3. Decide three things, each with a reason from these facts, and write them into `design.md`: the typeface and its sizes, at most five colors with their
   jobs, and how the page is divided. If the reason would fit any other company too, decide again.
4. Use real texts, prices and pictures. Say what is missing instead of inventing it, above all customers, numbers and ratings.

## After you wrote it

5. Run `python scripts/design_check.py FILE_OR_FOLDER`, and with `--all` for every place.
6. `shuts people out` and `slow or jumpy`: repair all of them. They are faults, whatever the style is.
7. `looks like a template`: one sign alone means nothing. With three or more go back to step 3, change the decision, not the decoration. If the user asked for
   exactly this look, keep it.
8. `ask the user` lists claims that need proof. `no system` lists colors and sizes that are nearly the same: merge them into the few from step 3.
9. Open the page and look at it, 360 pixels wide and 1280 pixels wide. Go through it with the Tab key only. Set the text to 200%. For Arabic, Hebrew, Persian
   or Urdu set `dir="rtl"` and look again. If you cannot open pages here, ask the user for two screenshots.
10. Run step 5 once more and tell the user what you changed and what is still open.

## Limits

It reads code and does not see the picture: whether a page is beautiful or clear is for step 9. It does not know components from other packages. Contrast is
only worked out where text and background stand in the same rule; for a whole style sheet use the skill color-contrast-fixer.
