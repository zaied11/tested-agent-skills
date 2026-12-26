---
name: subtitle-limits
description: "Writes, shortens and checks subtitles so that people can read them in time: characters a second and in a line for alphabets, Arabic, Hindi, Thai, Korean, Chinese and Japanese. Use to translate or tidy subtitles, SRT or VTT."
---

# Subtitle limits

A subtitle that is right but too long is not read. How much fits depends on the writing: 42 letters in a line in English or
Arabic, 16 characters in Chinese.

## Steps

1. Take the row of the writing in `references/limits.md`.
2. Work out how long each subtitle stands on the screen: end minus start.
3. Count its characters: letters, signs and spaces, both lines together. A line break counts as one space. Vowel signs above
   and below letters are not counted, nor are tags such as `<i>`. Count in writing for a text that is near the limit.
4. The text is too long when it has more characters than the table allows for its time. Then, in this order:
   - let it stand longer, if the next subtitle leaves room
   - move words to the subtitle before or after it, if the sentence allows it
   - shorten: leave out names that were just said, fillers and repetitions, and choose shorter words. Never leave out a
     "not", a number or a name that is new.
5. Break a long text into two lines of about the same length, never more. Break after a comma or before a small word such as
   "and", "that" or "with"; keep an article and its noun, or a first and last name, together. With two speakers each gets
   a line that starts with a hyphen.
6. Keep the numbers and times of the file as they are unless the user asked for other times. In SRT a time is written
   `00:01:02,500`, in VTT `00:01:02.500`.
7. Show every text you shortened beside the original, so that the user can check the meaning.

## Example

`00:00:10,000 --> 00:00:12,000` holds "I really do not think that we should go there tonight, Maria." These are 61 characters
for 2 seconds, and the table allows 40. Shorter: "I don't think we should go tonight." has 35.

## Other limits

- For children take 15 characters a second in most languages.
- Film distributors ask for less in Japanese: 4 characters a second and 13 in a line. If the film goes to one, ask for its
  own rules.
- Arabic, Hebrew, Persian and Urdu: write the period and the question mark where the sentence ends. If a player shows them on
  the wrong side, that is a fault of the player, and moving them by hand breaks the text in every other one.
- Subtitles for deaf viewers also name sounds and speakers, such as [door closes], and need that room too.

## Limits

This skill cannot hear the film. Whether a subtitle starts with the voice has to be checked in a player.
