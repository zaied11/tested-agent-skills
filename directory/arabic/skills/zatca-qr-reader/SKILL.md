---
name: zatca-qr-reader
description: "Shows what is inside the QR code of a Saudi ZATCA (Fatoora) e-invoice, such as seller, VAT number, time and totals. Use to read a Saudi invoice QR or قراءة رمز الفاتورة الإلكترونية."
---

# ZATCA QR reader

The square code on a Saudi simplified invoice holds a line of text that looks random. It is Base64, and inside are short
fields one after another.

## Steps

1. Get the text inside the code. From a photo, ask the user to scan it with any scanner app and paste the result.
2. Decode the Base64 text to bytes with code, not by eye. If you cannot run code, say so and stop here.
3. Read the bytes from the start: one byte for the number of the field, one byte for the length of the value, then the value
   itself. Repeat until the end.
4. Show fields 1 to 5 as text (UTF-8) and compare them with what is printed on the invoice. For fields 6 to 9 just say that they
   are there.
5. If a field number is not in the table, or a length runs past the end, say that the code is damaged or was built wrongly. Do
   not guess at the reason or repair it.

| Field | Content | Field | Content |
|---|---|---|---|
| 1 | Seller name | 6 | Invoice hash |
| 2 | VAT number | 7 | Signature |
| 3 | Time | 8 | Public key |
| 4 | Total with VAT | 9 | ZATCA stamp |
| 5 | VAT | | |

## Check your decoding first

This text

```text
ARVCb2JzIEJhc2VtZW50IFJlY29yZHMCDzEwMDAyNTkwNjcwMDAwMwMUMjAyMi0wNC0yNVQxNTozMDowMFoECjIxMDAxMDAuOTkFCTMxNTAxNS4xNQ==
```

must give: Bobs Basement Records, 100025906700003, 2022-04-25T15:30:00Z, 2100100.99, 315015.15.

## Limits

A readable code does not prove that an invoice is genuine or that ZATCA accepted it. This skill only reads. It does not check
the values or build a code.
