---
name: broken-tables
description: "Explains and repairs tables that open wrongly: damaged letters like Ã©, everything in one column, shifted rows, lost zeros, 1.23E+11, swapped dates, numbers that are text. Use when a CSV or Excel import fails, in any language and country."
---

# Broken tables

Most broken tables are not broken. They were opened in the wrong way, and the damage comes when somebody saves them like that. So the first advice is always:
**close it without saving, and keep the original.**

## Steps

1. Ask for the first ten lines as they stand in a plain text editor, and for what looks wrong. Private data can be replaced first.
2. Find the cause in the table below. Often there are two.
3. Say what the file really is: its encoding, its separator, its decimal sign, the order of its dates.
4. Tell the user how to open it rightly, with the clicks below.
5. If the table is small, write the repaired table. Letters can be put back with `references/letters.md`. Digits that are gone cannot: do not guess them.
6. Name the lines that somebody has to look at.

| What is seen | What it is | What to do |
|---|---|---|
| `Ã©` `Ã¼` `Ð¿` `Ø§` | the file is UTF-8 and was read as an old encoding | open it again as UTF-8 |
| `�` in the place of letters | an old encoding, read as UTF-8 | open it again with the encoding of its language |
| `?` in the place of letters, also in the text editor | the letters are lost | export again from the source |
| everything in one column | the separator is `;` or a tab, and the program expects a comma | name the separator when importing |
| some rows go one column too far | there is a separator inside a value | the value needs quotes: `"Berlin, Mitte"` |
| 01234 became 1234 | a code was taken for a number | import this column as text |
| `1.23E+11` | a long number was cut, its digits are gone | export again, and import as text |
| 3 April became 4 March | day and month were swapped | find a day above 12, then import with the right order |
| a sum is 0, and the numbers stand on the left | the numbers are text: another decimal sign, or a space in them | import with the right country |
| a cell begins with `=` `+` `-` `@` | a program may take it for a formula | careful with files from strangers |

A semicolon as separator is normal wherever 1,5 is written with a comma: in most of Europe, in Brazil, in Indonesia and other countries.

## Opening it rightly

- **Excel:** a new workbook, then Data, From Text/CSV. File Origin: `65001: Unicode (UTF-8)`, or the number from `references/letters.md`. Choose the delimiter.
  With Transform Data a column can be set to Text before it is loaded.
- **Google Sheets:** File, Import, Upload. Choose the separator, and take away the tick at "Convert text to numbers, dates, and formulas".
- **LibreOffice:** it asks when the file is opened: Character set, Separator options, and for each column a type, such as Text or Date (DMY).
- **Saving for other programs:** in Excel take "CSV UTF-8 (Comma delimited)".

## Example

```
Kunde;Ort;Betrag;Datum
MÃ¼ller;KÃ¶ln;1.250,50;03.04.2027
SÃ¸rensen;Ã…rhus;99,00;15.04.2027
0042;Bonn;1.200,00;01.04.2027
```

- Encoding: UTF-8, read as Western. `Ã¼` is ü, `Ã¶` is ö, `Ã¸` is ø, `Ã…` is Å.
- Separator: semicolon. Decimal sign: comma, with a point for thousands.
- Dates: the day comes first, because 15.04. can only be 15 April. So 03.04. is 3 April.
- `0042` in the column of the names looks like a number of a customer. Its zeros disappear unless the column is text.

| Kunde | Ort | Betrag | Datum |
|---|---|---|---|
| Müller | Köln | 1250.50 | 2027-04-03 |
| Sørensen | Århus | 99.00 | 2027-04-15 |
| 0042 | Bonn | 1200.00 | 2027-04-01 |

## Limits

When no date has a day above 12, nobody can tell 3 April from 4 March by looking: ask where the file comes from. A file with several faults one over the other
is best exported again.
