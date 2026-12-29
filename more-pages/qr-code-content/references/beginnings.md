# What the first characters say

Capital and small letters make no difference in the beginnings with a colon.

| Beginning | What it is | Look at |
|---|---|---|
| `https://`, `http://`, `www.` | a link | who owns the address |
| `WIFI:` | a Wi-Fi network | S: name, P: password, T: protection. `T:nopass` or no T is an open network, `T:WEP` is easy to break |
| `BEGIN:VCARD`, `MECARD:` | a contact card | FN or N: name, TEL: phone, EMAIL, URL |
| `BEGIN:VEVENT`, `BEGIN:VCALENDAR` | a calendar event | SUMMARY: title, DTSTART and DTEND: times, LOCATION |
| `tel:` | a phone number | numbers that cost extra. `*` and `#` change settings of the phone, such as call forwarding: warn |
| `SMSTO:`, `sms:` | a text message, ready to send | the number, and what the text orders or confirms |
| `mailto:`, `MATMSG:` | an email, ready to send | the receiver and the text |
| `geo:` | a place on the map | latitude, then longitude |
| `https://wa.me/` | a chat in WhatsApp | the number and the text ready to send |
| `LPA:1$` | an eSIM, a phone contract to install | most work only once: show it to nobody before it is installed |
| `otpauth://` | the secret for sign-in codes | whoever has it can make the codes: warn, no picture of it |
| `https://discord.com/ra/`, `https://s.team/q/`, `tg://login`, `sgnl://linkdevice`, `FIDO:/` | a sign-in for another device | whoever shows it gets into the account of the person who confirms. Only scan it when you started the sign-in yourself |
| `HC1:`, `shc:/` | a health certificate | it holds name, birth date and health data: do not share |
| `M1` and capital letters | a boarding pass | whoever has a picture can open the booking: do not post it |
| `https://id.gs1.org/01/` | a product number | the digits after /01/, then /10/ batch, /21/ serial number, ?17= use by |
| `upi://pay` | a payment, India | pa: UPI ID, pn: name, am: amount. Nobody has to scan or enter a PIN to receive money |
| `upi://mandate` | repeated payments, India | warn: it is not a single payment |
| `wxp://`, `https://qr.alipay.com/` | a payment in WeChat or Alipay, China | only the app shows who gets the money: read the name there |
| `000201` | a payment code of a shop or person, many countries | see `payment-codes.md` |
| `BCD` | a bank transfer in euros | see `payment-codes.md` |
| `SPC` | a Swiss QR bill | see `payment-codes.md` |
| `SPD*`, `UPNQR`, `HCT`, `K:PR`, `ST0001` | bank transfers of single countries | see `payment-codes.md` |
| `javascript:`, `data:`, `file:` | a command for the browser | no honest code needs it: warn |

## Receipts and invoices

| Beginning | Country | What it shows |
|---|---|---|
| `t=20270304T1530&s=` | Russia, receipt | t: time, s: amount |
| `_R1-AT` | Austria, receipt | the parts between `_`: cash register, number, time, amounts for each tax rate |
| `V0;` | Germany, receipt | the parts between `;`: cash register, amounts for each tax rate, times |
| `A:` and nine digits, then `*B:` | Portugal, invoice | A: tax number of the seller, F: date, N: tax, O: total |
| `01,` and two digits and `,` | China, invoice (fapiao) | code, number, amount, date |
| `AQ`, `AR`, `AS` or `AT`, then letters and digits | Saudi Arabia, invoice | Base64: seller, tax number, time, total, tax. It needs a tool to decode |
| `https://www.afip.gob.ar/fe/qr/`, `https://www.arca.gob.ar/fe/qr/` | Argentina, invoice | the part after `p=` is Base64: date, seller, amount |

Anything else is plain text, or data that only the app of the maker can read. Say so, and do not invent a meaning.
