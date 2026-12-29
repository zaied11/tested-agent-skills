---
name: compare-two-lists
description: "Finds what changed between two versions of a table: new rows, rows that are gone, and every changed cell with its old and new value. With formulas for Excel, Google Sheets and LibreOffice. Use for price lists, stock, exports and member lists."
---

# Compare two lists

Row 12 of the new list is seldom row 12 of the old one. So do not compare line by line: find what makes a row unmistakable, and compare by that.

## Steps

1. Ask which list is the old one, and which column names a row without doubt: an article number, an email, a customer number. A name is only second best. Two
   columns together are fine, such as date and shop.
2. Does the same key stand twice in one of the lists? Then stop and show these rows, because every comparison would be wrong.
3. Sort the rows into three groups:
   - only in the new list: **new**
   - only in the old list: **gone**
   - in both: compare cell by cell, and write down old → new
4. What only looks different is no change: 5 and 5.0; `1.250,00 €` and 1250; 31/12/2026 and 2026-12-31; spaces around a value; another order of rows or columns.
   For capitals ask.
5. Leave out columns that change every time, such as "last updated".
6. Check the count: old rows - gone + new = rows of the new list. If that is not so, a row was lost on the way.
7. Report the numbers first, then the changes that matter, the largest first. A price that is suddenly ten times as high is mostly a slipped decimal point: name it.

For more than about 100 rows give the user the formulas. Reading long lists goes wrong, for people and for Claude.

## Formulas

Both lists stand in one workbook, on the sheets `Old` and `New`, with the key in column A and the value to compare in column B. These go into the second row of
the sheet `New` and are filled down:

| Question | Column | Formula |
|---|---|---|
| Does the key stand there twice? | D | `=COUNTIF(A:A,A2)>1` |
| Is the row new? | E | `=IF(COUNTIF(Old!A:A,A2)=0,"new","")` |
| What was the old value? | F | `=IFERROR(INDEX(Old!B:B,MATCH(A2,Old!A:A,0)),"")` |
| Did it change? | G | `=IF(AND(E2="",F2<>B2),F2&" → "&B2,"")` |

On the sheet `Old`: `=IF(COUNTIF(New!A:A,A2)=0,"gone","")`

- In many countries a formula takes `;` where these have `,`.
- LibreOffice writes a column of another sheet in its own way: click that column while you type the formula.
- `COUNTIF` can take 007 and 7 for the same, looks only at the first 15 digits of long numbers, and reads `*` and `?` as placeholders. For such keys take
  `=SUMPRODUCT(--(Old!A$2:A$5000=A2))` in its place.
- A number that is stored as text is not equal to the number. Then write `A2&""` on both sides.

## Example

Old list:

| Number | Name | Price | Stock |
|---|---|---|---|
| A100 | Mug | 8.50 | 40 |
| A101 | Plate | 12.00 | 15 |
| A102 | Bowl | 9.90 | 0 |
| A104 | Jug | 24.00 | 6 |

New list:

| Number | Name | Price | Stock |
|---|---|---|---|
| A101 | Plate | 12.0 | 12 |
| A100 | Mug | 8.90 | 40 |
| A103 | Cup | 7.50 | 30 |
| A104 | Jug | 240.00 | 6 |

Result: 1 new, 1 gone, 3 cells changed. The count is right: 4 - 1 + 1 = 4.

- **A104 Jug, price: 24.00 → 240.00.** Ten times as much. A slipped decimal point? Please look before the list goes out.
- A100 Mug, price: 8.50 → 8.90
- A101 Plate, stock: 15 → 12. The price is the same, 12.00 and 12.0.
- New: A103 Cup, 7.50, stock 30
- Gone: A102 Bowl. Its stock was 0, so it may have been taken out on purpose.

## Limits

This shows what changed, not who changed it or why. When both lists come from different people and the names are spelled differently, the names have to be
matched first.
