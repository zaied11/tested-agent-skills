---
name: letters-from-a-list
description: "Writes the same letter or email to many people from a table, without mixing up a name or filling a gap: a check of the table first, greetings in 16 languages with and without Mr or Ms, and a count at the end. Use for invitations, reminders or notices."
---

# Letters from a list

The mistakes that hurt are always the same: "Dear ,", the wrong name above the right address, and a "Mr" for a woman. So look at the table before the first letter
is written.

## Steps

1. Write the text with the user and put the names of the columns in curly brackets where the values belong: `Dear {name}`, `{amount}`, `{date}`.
2. Compare the brackets with the table. Every bracket needs a column of exactly this name.
3. Look at the table, row by row, and list what is wrong: empty cells in a column that the text needs, the same person twice, a first name in the column for family
   names, a date that can be read in two ways. Ask the user. Never fill a gap yourself.
4. Settle the greeting with the table below. If the list does not say whether somebody is addressed as Mr or Ms, take the neutral form. Do not guess it from the
   first name.
5. Show the user one finished letter, best that of the person with the longest name, and wait for a yes.
6. Write the letters in the order of the table. Copy every value exactly, also accents and capital letters. A line that would be empty, such as a second line of the
   address, is left out.
7. Count: as many letters as rows, and no curly bracket left in any of them. Compare three letters with their rows, the first, the last and one with an empty cell.
8. For more than about 20 rows a program is safer than writing. Explain the way in the user's own program: Word and LibreOffice call it mail merge.

Nothing is sent here. The user sends the letters.

## Greetings

The family name is Novak, the first name Alex.

| Language | Ms | Mr | Neutral |
|---|---|---|---|
| English | Dear Ms Novak, | Dear Mr Novak, | Dear Alex Novak, |
| German | Sehr geehrte Frau Novak, | Sehr geehrter Herr Novak, | Guten Tag Alex Novak, |
| French | Madame, | Monsieur, | Bonjour Alex Novak, |
| Spanish | Estimada Sra. Novak: | Estimado Sr. Novak: | Hola, Alex Novak: |
| Portuguese | Prezada Sra. Novak, | Prezado Sr. Novak, | Olá, Alex Novak, |
| Italian | Gentile Sig.ra Novak, | Gentile Sig. Novak, | Gentile Alex Novak, |
| Dutch | Geachte mevrouw Novak, | Geachte heer Novak, | Geachte Alex Novak, |
| Swedish | Hej Alex Novak, | Hej Alex Novak, | Hej Alex Novak, |
| Polish | Szanowna Pani, | Szanowny Panie, | Dzień dobry, |
| Turkish | Sayın Alex Novak, | Sayın Alex Novak, | Sayın Alex Novak, |
| Russian | Уважаемая госпожа Новак! | Уважаемый господин Новак! | Здравствуйте, Алекс Новак! |
| Arabic | السيدة نوفاك المحترمة، | السيد نوفاك المحترم، | تحية طيبة، |
| Hindi | आदरणीय श्रीमती नोवाक, | आदरणीय श्री नोवाक, | नमस्ते, |
| Indonesian | Yth. Ibu Novak, | Yth. Bapak Novak, | Yth. Alex Novak, |
| Chinese | 尊敬的诺瓦克女士： | 尊敬的诺瓦克先生： | 您好： |
| Japanese | ノバク様 | ノバク様 | ノバク様 |

In Chinese, Japanese, Korean, Vietnamese and Hungarian the family name comes first. In German the text goes on with a small letter after the comma, in English with a
capital one.

## Example

| name | street | city | amount |
|---|---|---|---|
| María José Ortega | Calle Luna 5 | Sevilla | 45.00 |
| Bjørn Ås | | Oslo | 120.50 |
| maria jose ortega | Calle Luna 5 | Sevilla | 45.00 |

Before writing, tell the user: "Row 2 has no street. Rows 1 and 3 look like the same person, once without accents. May I write two letters, to María José Ortega
and to Bjørn Ås, and which street belongs to him?"

## Limits

A letter to many people can need their consent, above all when it advertises something. That is a question for the user, not for the table.
