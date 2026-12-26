# Payment codes

## Codes that begin with 000201

Shops and people in Brazil, India, Thailand, Singapore, Indonesia, Malaysia, Vietnam, the Philippines, Hong Kong and many more
countries use this form. It is a chain of parts: two digits for the name of the part, two digits for its length, then
the content. Go through it from the left, part by part, and never skip one.

Example: `5802BR5909ANA SILVA6009SAO PAULO` is

- 58, length 02: `BR`, the country
- 59, length 09: `ANA SILVA`, the name
- 60, length 09: `SAO PAULO`, the city

| Part | Meaning |
|---|---|
| 00 | always 01 |
| 01 | 11: used again and again, 12: made for one payment |
| 02 to 05, 15, 16 | card systems |
| 26 to 51 | account at a payment system. The content is again a chain of parts: 00 names the system |
| 52 | kind of shop |
| 53 | currency as a number, see below |
| 54 | amount. If it is missing, the payer types it in |
| 55, 56, 57 | tip or fee: 01 the payer chooses, 02 a fixed amount (56), 03 a percentage (57) |
| 58 | country, two letters |
| 59 | name of the receiver |
| 60 | city |
| 62 | more: 01 bill number, 05 reference, 08 purpose |
| 63 | check sum, always the last part with 4 characters. It cannot be tested by hand: say that you did not test it |

If the lengths do not fit, the code was cut off or changed: warn.

| Part 00 inside 26 to 51 | System | What follows |
|---|---|---|
| br.gov.bcb.pix | Pix, Brazil | 01 Pix key: phone, email, CPF, CNPJ or a random key; 25 an address from which the app takes the amount |
| A000000677010111 | PromptPay, Thailand | 01 phone, 02 ID or tax number, 03 wallet |
| A000000677010112 | PromptPay for bills, Thailand | 01 biller, 02 and 03 references |
| A000000727 | VietQR, Vietnam | 01 again a chain: 00 number of the bank, 01 account |
| SG.PAYNOW | PayNow, Singapore | 02 receiver |
| ID.CO.QRIS.WWW | QRIS, Indonesia | 02 number of the shop |
| A0000006150001 | DuitNow, Malaysia | the account |
| hk.com.hkicl | FPS, Hong Kong | 02 FPS number, 03 phone, 04 email |
| com.p2pqrpay, ph.ppmi.p2m | QR Ph, Philippines | the account |
| A000000524 | Bharat QR, India | 01 UPI ID |
| jp.or.paymentsjapan | JPQR, Japan | the number of the shop |

| Number | Currency | Number | Currency | Number | Currency | Number | Currency |
|---|---|---|---|---|---|---|---|
| 032 | ARS | 344 | HKD | 484 | MXN | 710 | ZAR |
| 036 | AUD | 348 | HUF | 524 | NPR | 756 | CHF |
| 050 | BDT | 356 | INR | 554 | NZD | 764 | THB |
| 116 | KHR | 360 | IDR | 566 | NGN | 784 | AED |
| 124 | CAD | 368 | IQD | 586 | PKR | 818 | EGP |
| 144 | LKR | 376 | ILS | 604 | PEN | 826 | GBP |
| 152 | CLP | 392 | JPY | 608 | PHP | 840 | USD |
| 156 | CNY | 404 | KES | 643 | RUB | 858 | UYU |
| 170 | COP | 410 | KRW | 682 | SAR | 936 | GHS |
| 203 | CZK | 418 | LAK | 702 | SGD | 978 | EUR |
| 208 | DKK | 458 | MYR | 704 | VND | 986 | BRL |

## Codes in lines

**BCD, a transfer in euros.** Line 1 BCD, 2 version 001 or 002, 3 encoding, 4 SCT or INST (at once), 5 BIC, 6 name of the receiver, 7 IBAN, 8 amount
such as EUR12.50, 9 purpose, 10 reference, 11 message, 12 a note. Lines at the end can be missing. The amount is always in
euros.

**SPC, a Swiss QR bill.** Line 4 IBAN, which begins with CH or LI. 5 to 11 the receiver: kind of address, name, street and number,
postal code and town, country. 19 amount, 20 CHF or EUR. 21 to 27 the payer. 28 kind of reference: QRR, SCOR or NON.
29 reference, 30 message, 31 EPD. If line 31 is not EPD, a line is missing or too many: warn.

## Codes of single countries

| Beginning | Country | How to read it |
|---|---|---|
| `SPD*1.0*` | Czechia | parts between `*`: ACC IBAN, AM amount, CC currency, RN receiver, DT due date, X-VS variable symbol, MSG message |
| only 0-9 and A-V, more than 100 characters | Slovakia, PAY by square | packed: only a bank app or a program can read it |
| `UPNQR` | Slovenia | lines: 9 amount in cents, 13 purpose, 14 due date, 15 IBAN of the receiver, 16 reference, 17 to 19 receiver |
| `HCT` or `RTP` | Hungary | lines: 5 name, 6 IBAN, 7 amount such as HUF1000, 8 valid until, 10 message. RTP asks for money |
| `\|PL\|` near the beginning | Poland | parts between `\|`: tax number, PL, account of 26 digits, amount in grosz, receiver, message |
| `K:PR\|` | Serbia | parts between `\|`: R account of 18 digits, N receiver, I amount such as RSD3596,13, S purpose, RO reference |
| `ST0001` | Russia | after the sign that divides the parts: Name, PersonalAcc 20 digits, BankName, BIC 9 digits, Sum in kopecks, Purpose |

An IBAN inside a code can be checked for its length and check digits like any other: the skill bank-details has the forms.

## Before the user pays

- Does the name in the bank app fit the shop or the person?
- Is the amount right, and the currency?
- A code without an amount is used many times, and a sticker with another code can be put over it. Ask for the name before you pay.
- Whoever scans a code pays. To receive money nobody has to scan a code or enter a PIN.
