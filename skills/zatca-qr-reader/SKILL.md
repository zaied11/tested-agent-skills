---
name: zatca-qr-reader
description: "Shows what is inside the QR code of a Saudi ZATCA (Fatoora) e-invoice, such as seller, VAT number, time and totals. Use to read a Saudi invoice QR or قراءة رمز الفاتورة الإلكترونية."
---

# ZATCA QR reader

The square code on a Saudi simplified invoice holds a line of text that looks random. `scripts/zatca_qr_read.py` turns
it into the seller, VAT number, time and amounts. It needs Python 3.9+ and nothing else.

## Steps

1. Get the text inside the code. From a photo, ask the user to scan it with any scanner app and paste the result.
2. Run `python scripts/zatca_qr_read.py "TEXT"`.
3. Show the fields and compare them with what is printed on the invoice.
4. If it says "Not readable", tell the user the code is damaged or was built wrongly. Do not guess at the reason.

A readable code does not prove that an invoice is genuine or that ZATCA accepted it.

## Limits

It only reads. It does not check the values, explain why a code fails, or build one.
