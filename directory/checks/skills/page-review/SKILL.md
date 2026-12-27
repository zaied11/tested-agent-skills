---
name: page-review
description: "Reviews the code of a web page: contrast with exact tables, keyboard, labels, phones, pictures that jump, right-to-left languages, claims without proof and signs of a template. Use after a page or component was written or changed."
---

# Page review

Advice about good design is easy to read and easy to forget. Go through the finished code with this list and name every place with file and line.

## Before the first line of code

1. Which person, in which situation, shall do which one thing on this page? Ask if it is not clear.
2. Collect five facts from the real subject: material, tools, place, words, colors. A bakery has flour, paper bags and a price board.
3. Decide typeface, at most five colors with their jobs, and the division of the page, each with a reason from these facts. If the reason would fit any
   other company too, decide again.
4. Use real texts, prices and pictures. Say what is missing instead of inventing it.

## It shuts people out: repair all of it

| Look for | Repair |
|---|---|
| text and background that are too alike | look up the pair in `references/contrast.md`; 4.5 to 1 for small text, 3 to 1 for large text and icons |
| something other than a button or link that reacts to a click | a button for an action, a link with an address for another page |
| a focus ring that was removed | an own ring that can be seen |
| a field without a label; a placeholder is none | a label that stays |
| a button with only an icon | a name for screen readers (aria-label) |
| a picture without a description (alt) | what it shows; an empty one when it is only decoration |
| text under 12 px, text in fields under 16 px | larger; iPhones zoom into the page when a smaller field is touched |
| touch areas under 24 px | 24 px at least, 44 px is comfortable |
| no language on the page, zoom forbidden, pasting blocked | set the language, allow both |
| headings that leave out a level, more than one main heading | one h1, then h2, h3 in order |
| movement without a way to switch it off | honor prefers-reduced-motion |
| left and right as fixed sides | start and end, so that Arabic, Hebrew, Persian and Urdu stand on the right side |
| wide spacing between letters in Arabic script | none; it tears joined letters apart |

## Slow or jumpy

- Pictures without width and height, animated GIFs, a font loaded with `@import`, text that stays invisible until its font is there.
- `transition: all`, and movement of width, height, top or margin. Move with transform and opacity.
- `100vh`: on phones it is higher than the screen. `100dvh` or `100svh` fits.

## Ask the user

Every number, rating, customer name and quotation: is it true, and can it be shown? Invented proof is forbidden in many countries.

## Looks like a template

Purple gradient, text filled with a gradient, everything in the same rounded box, a colored stripe on one side of the box, emoji as icons, a small
spaced label above each heading, cards that jump under the mouse, sections that fade in while scrolling, words such as "seamless" or "elevate".

One sign means nothing. With three or more go back to step 3 above and change the decision, not the decoration. If the user asked for this look, keep it.

## At the end

Look at the page 360 and 1280 pixels wide, with the Tab key only, and with the text at 200%. If you cannot see pages here, ask the user for two pictures.
Tell the user what you changed and what is still open.

## Limits

Code does not show whether a page is beautiful or clear. Colors that a program puts together while the page is open have to be looked at there.
