---
name: qr-code-explainer
description: "Says what is inside a QR code before anyone opens, signs in or pays: links, Wi-Fi, contacts, payment and invoice codes of many countries. Warns about look-alike addresses, damaged codes and stolen sign-ins."
---

# QR code explainer

`scripts/qr_explain.py` puts the content of a QR code into plain words and points out what is broken or looks like a
trick. It opens nothing and sends nothing. Python 3.9+, no packages for text.

## Steps

1. Get the text of the code. Most scanner apps show it before they open anything. Then run
   `python scripts/qr_explain.py "https://example.com/menu"`. Save codes with several lines in a file and give its name.
2. From a photo or screenshot: `python scripts/qr_explain.py --image photo.png`. This needs
   `pip install opencv-python-headless`. A picture you can see but not run a program on: do not guess the content.
3. Say in the user's language what the code does and to whom it leads: the owner of the website, the receiver and the
   amount of a payment, the name of a network.
4. Pass on every line that starts with WARNING or careful, in your own words. For a payment add that the name in the bank
   app counts, not the one printed beside the code.

It knows:

- links, Wi-Fi, contacts, events, messages, places, eSIM, boarding passes, sign-ins from another device, crypto addresses
- payments: SEPA, Swiss QR bill, Pix, UPI, PromptPay, PayNow, VietQR, QRIS, DuitNow, FPS and every other code of the
  international EMV form; the national codes of the Czech Republic, Hungary, Poland, Russia, Serbia, Slovakia, Slovenia
  and Ukraine
- invoices and receipts of Argentina, Austria, China, Germany, India, Portugal, Russia, Saudi Arabia and Turkey

## Limits

No warning does not mean that a code is honest: a new website of a thief looks normal. A right check sum proves that the
code is undamaged, not who made it. Signatures of invoices and tickets are not verified. Wallet codes that customers show
at a till, and most tickets, can only be read by the app that made them. The codes of Hungary, Poland, Slovenia and Ukraine
were tried on examples written after the published rules, not on real bills.
