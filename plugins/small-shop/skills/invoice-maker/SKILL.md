---
name: invoice-maker
description: "Makes an invoice, quote or receipt as a clean page to print or save as PDF, with exact totals, one or two taxes and discounts, in 35 languages and any currency. Use to bill a customer, or many at once from one table."
---

# Invoice maker

`scripts/make_invoice.py` adds everything up and writes one page per invoice. Python 3.9+, no packages.

## Steps

1. Ask for what is missing: the user's name, address and tax number, the customer, the lines, the tax rate, the currency and
   the next invoice number. Never invent a number, a rate or an address.
2. Save the user's own details once as `me.txt`, one line each, and use the file every time.
3. Put the lines into a table (Excel or CSV): `description, qty, unit_price`, and when needed `unit, discount, tax`.
4. Run, for example:
   `python scripts/make_invoice.py items.csv --seller me.txt --buyer "Acme GmbH; Ring 7; 10115 Berlin" --number 2027-001 --date 2027-01-05 --due 14 --tax 19 --currency EUR --lang de -o invoice.html`
   - `--kind quote` or `--kind receipt`; `--title "Tax invoice"` for another word at the top
   - `--tax 9+9 --tax-name CGST+SGST` for two taxes, `--tax-included` when the prices contain the tax
   - `--discount 5%`, `--paid 200`, `--payment "IBAN ...; BIC ..."`, `--notes "..."`, `--logo logo.png`
   - `--lang` sets the words and the way numbers are written; `es-MX` or `de-CH` for one country. `--paper Letter` for the USA.
5. Many at once: add the columns `number` and `buyer` (lines of the address with `;` between them). Rows with the same number
   become one invoice, each on its own page.
6. Read the printed totals and the page itself before you hand it over. If you can make a PDF here, do it and look at it;
   otherwise tell the user to open the page and choose Print, then Save as PDF.

## Limits

It does not know the law. What an invoice must show differs: often a tax number, a running number without gaps, the date of
delivery and the reason when there is no tax. Look it up for the user's country and put it into `--notes`. In many countries
invoices between companies must go through an electronic system, such as in Italy, Mexico, Brazil, India or Saudi Arabia; this
page is not such an invoice.
