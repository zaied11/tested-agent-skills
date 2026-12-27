---
name: regex-review
description: "Reviews a regular expression by hand: what it accepts by mistake, shapes that can freeze a server, and what differs between Python, JavaScript, Dart, Java, Go and C#. Holds checked patterns for dates, phones and IDs. Use to write or repair a regex."
---

# Regex review

A pattern that looks right mostly has one of three faults: it accepts too much, it refuses people from another country, or it hangs on a long text.

## Steps

1. Collect examples before you look at the pattern: at least three texts that must match and three near misses that must not. Ask for real ones, from every
   country the text can come from.
2. Look at the ends. Without `^` and `$` a pattern also matches in the middle of a longer text.
3. Look at every point. `.` matches any sign; a real point is `\.`.
4. Walk through each example by hand, sign by sign, and write down where it stops. Do not say "matches" without having done that.
5. Compare the pattern with the shapes that can hang. If one is there and the text comes from strangers, it has to be rewritten.
6. Ask which language uses the pattern, and look at the table of differences.
7. Give the user the pattern together with its examples. They belong in the tests of the project, and there they are really tried.

## Shapes that can hang

A pattern hangs when the same text can be divided in many ways. Thirty signs are enough.

- `^(a+)+$` hangs on many a and then another sign. Write `^a+$`.
- `^(\w+\s?)*$` hangs on a long word and then a mark. Write `^(\w+(\s\w+)*\s?)?$`.
- `^(\d+)*$` hangs on many digits and then a letter. Write `^\d*$`.
- `^(.*,)*$` hangs on many commas and then another sign. Write `^([^,]*,)*$`.
- `^(a|aa)+$` hangs on many a and then another sign, because two a fit in two ways. Write `^a+$`.

`^(\w|\d)+$` hangs in JavaScript and not in Python. So a quick try in one language says little about another.

## What differs between languages

| | Python | JavaScript, Dart | Java | Go | C# |
|---|---|---|---|---|---|
| `\d` matches | digits of all scripts | 0 to 9 | 0 to 9 | 0 to 9 | digits of all scripts |
| `\w` matches | letters of all scripts | English letters, digits, `_` | English letters, digits, `_` | English letters, digits, `_` | letters of all scripts |
| `$` also before a line break at the end | yes | no | yes | no | yes |
| named group | `(?P<name>...)` | `(?<name>...)` | `(?<name>...)` | `(?P<name>...)` | `(?<name>...)` |
| all letters, `\p{L}` | not in `re` | JavaScript with the flag `u`, Dart with `unicode: true` | yes | yes | yes |
| looking ahead, `(?=...)` | yes | yes | yes | no | yes |
| can hang | yes | yes | yes | no | yes |

`[0-9]` is the same everywhere. `[A-Za-z]` refuses José, Łukasz, Анна and 王芳. For names of people take `[\p{L}\p{M}]`; the marks are needed for Hindi, Thai and
Arabic.

## Checked patterns

- **Date** as 2027-03-31: `^[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])$`. Yes: `2027-03-31`. No: `2027-13-01`, `27-03-31`.
- **Time** as 23:59: `^([01][0-9]|2[0-3]):[0-5][0-9]$`. Yes: `00:00`, `23:59`. No: `24:00`, `9:30`.
- **Phone number** with its country code: `^\+[1-9][0-9]{6,14}$`. Yes: `+9647700000000`, `+4930123456`. No: `07700000000`, `+0123456789`.
- **Email**, roughly: `^[^@\s]+@[^@\s]+\.[^@\s]+$`. Yes: `a.b@shop.example`. No: `a.b@shop`, `a b@shop.example`.
- **UUID**: `^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$`. Yes: `123e4567-e89b-12d3-a456-426614174000`. No: `123e4567e89b12d3a456426614174000`.
- **Color** as #RRGGBB: `^#[0-9A-Fa-f]{6}$`. Yes: `#1a73E8`. No: `#fff`, `1a73E8`.
- **IPv4 address**: `^((25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9]?[0-9])\.){3}(25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9]?[0-9])$`. Yes: `192.168.0.1`. No: `256.1.1.1`,
  `1.2.3`, `01.2.3.4`.
- **Name in a web address**: `^[a-z0-9]+(-[a-z0-9]+)*$`. Yes: `blue-shoes-2`. No: `-blue`, `blue--shoes`, `Blue`.
- **Amount** with a point: `^[0-9]+(\.[0-9]{1,2})?$`. Yes: `12`, `12.5`, `12.50`. No: `12.`, `.5`, `12,50`.

The date pattern accepts 31 February: whether a day exists is a question for the calendar. Whether an email address exists is only shown by a mail to it.

## Example

"Does `\d{3}-\d{4}` check our order numbers, such as 123-4567?"

- `123-4567` matches. So does `9123-45678`, because the ends are open: it finds `123-4567` in the middle.
- In Python and C# it also accepts Arabic digits. Ask whether that is wanted.
- Better: `^[0-9]{3}-[0-9]{4}$`. It takes `123-4567` and refuses `9123-45678`, `123-456` and `123 4567`.

## Limits

Reading a pattern by hand is slow and can go wrong with long ones. The last word have the examples in the tests of the project.
