---
name: qr-code-content
description: "Explains the text inside a QR code before anyone opens, signs in or pays: links, Wi-Fi, contacts, eSIM and payment codes of many countries, with the signs of a trick. Use when someone asks what a QR code does or if it is safe."
---

# What a QR code says

## Steps

1. Get the text of the code. Most scanner apps show it before they open anything, and the user can copy it from there. If you
   only see a picture and have no tool that decodes it, say so and ask for the text. Never guess the content from the
   look of a code or from the words printed around it.
2. Find the beginning of the text in `references/beginnings.md`. It tells what the code does and what to look at.
3. For a payment open `references/payment-codes.md` and take the code apart.
4. Say in plain words, in the user's language:
   - what happens when the code is scanned and confirmed
   - to whom it leads: the owner of the website, or the receiver and the amount
   - what is not right, with the reason
5. For a payment add that the name shown in the bank app counts, not the name printed beside the code.

Do not open the link yourself to find out what it does, unless the user asks for it.

## Who owns a link

Read the address between `https://` and the next `/` from right to left. The owner is the last part and the one before it:
`mybank.com.pay-secure.example` belongs to `pay-secure.example`. With endings such as `.co.uk`, `.com.br` or `.com.tr` it is
the last three parts.

Warn when:

- the name of a bank or a brand stands anywhere but in the owner: `mybank.login-check.example`
- the owner is written almost like a name the user knows: `rnybank` for `mybank`, 1 for l, 0 for o, or letters of another
  alphabet, which often show as `xn--`
- there is an `@` before the first `/`: everything before it is decoration
- the address is a bare number, such as `https://203.0.113.7/pay`
- it ends in `.apk`, `.exe`, `.msi`, `.dmg` or `.mobileconfig`: it installs something

Mention, without alarm:

- short links such as `bit.ly` or `t.co` hide where they go: ask for the full address
- on hosts such as `github.io`, `netlify.app`, `sites.google.com` or `forms.gle` anybody can publish a page
- `http://` without s: what is typed there can be read on the way

## Example

`https://www.mybank.example@pay-now.example/invoice?id=7`: a link. Everything before the `@` is decoration, and the page belongs
to `pay-now.example`, not to the bank. Do not enter a password or a card there. If there really is an invoice, it also
shows in the bank's own app, or on its website when the address is typed by hand.

## Limits

No sign of a trick does not mean that a code is honest: the new website of a thief looks normal. A sticker can be put over the
right code, so look at the paper too. Tickets, member cards and codes that a customer shows at a till can only be read by the
app that made them; treat them like a key and share no picture.
