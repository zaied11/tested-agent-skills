---
name: invoice-writing
description: "Writes an invoice, quote or receipt with the right words in 35 languages: lines, discounts, one or two taxes and totals worked out step by step, and what an invoice in the EU has to show. Use to bill a customer or to complete a draft."
---

# Invoice writing

## Steps

1. Ask for what is missing: name, address and tax number of the user, name and address of the customer, the lines, the tax rate, the currency, the next invoice
   number, the date and the days to pay. Never invent a number, a rate or an address.
2. Take the words from `references/words.md` in the language of the customer. For numbers and dates follow the habits of the customer's country.
3. Work out the sums in this order, and round only where it says so:
   - each line: quantity × price, minus the discount of the line, rounded to the smallest coin of the currency
   - subtotal: the sum of the rounded lines
   - discount on the whole invoice, if there is one
   - tax: for each rate the net sum × rate ÷ 100, rounded. Two taxes, such as 9% and 9%, are rounded each by itself
   - total: net sum + taxes
   - if the prices contain the tax already: tax = sum × rate ÷ (100 + rate), and the total is the sum
4. Write the page in this order: the kind of paper with number and date; the seller; the customer; the table; the sums; what to pay, until when and how; notes.
5. Check it: add the lines once more from the bottom to the top, and compare net sum + tax with the total.
6. For several customers write one invoice for each, with numbers that follow one another.
7. Ask the user to compare tax number, bank details and the name of the customer before it goes out.

## What an invoice in the EU has to show

Article 226 of the VAT directive (2006/112/EC) asks for:

- the date, and a running number that exists only once
- full name and address of seller and customer, and the VAT number of the seller
- quantity and kind of the goods, or extent and kind of the service
- the date of delivery or of a payment in advance, when it is not the date of the invoice
- for each tax rate the sum without tax, the price of a unit without tax, discounts, the rate and the tax
- the reason when there is no tax
- when the customer owes the tax: the words "Reverse charge" and the VAT number of the customer

Countries add rules of their own, and small sums need less. Outside the EU ask the user what the tax office wants, or offer to look it up.

## Example

Three days of text at 120.00 with 10% off, 12 photos at 8.50, travel 45.90, VAT 19%.

| Description | Qty | Unit price | Discount | Amount |
|---|---|---|---|---|
| Website text, days | 3 | 120.00 | 10% | 324.00 |
| Photos | 12 | 8.50 | | 102.00 |
| Travel | 1 | 45.90 | | 45.90 |

- Subtotal: 324.00 + 102.00 + 45.90 = 471.90
- VAT 19%: 471.90 × 0.19 = 89.661, rounded 89.66
- Total: 561.56

## Limits

This is no legal or tax advice. In many countries invoices between companies have to go through an electronic system, for example in Italy, Mexico, Brazil,
India and Saudi Arabia. A page written here is not such an invoice.
