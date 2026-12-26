# Countries without an IBAN

The name of the account holder, as the bank knows it, is needed everywhere. Lengths were compared with the list that Stripe
publishes for payouts, on 26 December 2026. "By bank" means that no common length exists.

| Country | What names the bank | Account |
|---|---|---|
| Argentina | nothing more | CBU or CVU, 22 digits, or the alias |
| Australia | BSB, 6 digits | 4 to 9 digits |
| Bangladesh | routing number, 9 digits | 13 to 17 digits |
| Canada | institution number, 3 digits, and transit number, 5 digits | by bank, mostly 7 to 12 digits |
| Chile | bank | 5 to 25 digits, kind of account, tax number (RUT) of the holder |
| China | bank and branch | by bank, mostly 16 to 19 digits; the name in Chinese characters |
| Colombia | bank | 9 to 16 digits, kind of account (ahorros or corriente), ID number of the holder |
| Ecuador | bank | 5 to 18 digits, kind of account |
| Ethiopia | bank | 13 to 16 digits |
| Ghana | sort code, 6 digits | 8 to 20 digits |
| Hong Kong | bank code, 3 digits | branch, 3 digits, and account, 6 to 9 digits |
| India | IFSC, 11 characters: 4 letters, a zero, 6 letters or digits | by bank, 9 to 18 digits |
| Indonesia | bank, or its code of 3 digits | by bank |
| Japan | bank code, 4 digits, and branch code, 3 digits | 7 digits, kind of account (普通 ordinary, 当座 current), the name in katakana |
| Kenya | bank and branch | by bank |
| Korea | bank | 11 to 15 digits |
| Malaysia | bank | 5 to 17 digits |
| Mexico | nothing more | CLABE, 18 digits |
| New Zealand | part of the number | 15 or 16 digits: bank 2, branch 4, account 7, ending 2 or 3 |
| Nigeria | bank | NUBAN, 10 digits |
| Paraguay | bank | up to 16 digits |
| Peru | nothing more | CCI, 20 digits |
| Philippines | bank | up to 17 digits |
| Singapore | bank code, 4 digits, and branch code, 3 digits | by bank |
| South Africa | branch code, 6 digits | by bank, up to 16 digits |
| Sri Lanka | bank code, 4 digits, and branch code, 3 digits | 10 to 18 digits |
| Taiwan | bank code, 3 digits, and branch code, 4 digits | 10 to 14 digits |
| Tanzania | bank | 10 to 14 characters |
| Thailand | bank | 6 to 15 digits, mostly 10 |
| United States | routing number, 9 digits | by bank, up to 17 digits; checking or savings |
| Uruguay | bank | up to 12 digits |
| Vietnam | bank | by bank |

For any other country without an IBAN ask for the name of the bank, its BIC and the account number.

## Two ways in the same country

- **Brazil:** inside the country the Pix key, or bank (3 digits), branch (4 digits), account and CPF or CNPJ. From abroad the IBAN.
- **United Kingdom:** inside the country sort code (6 digits) and account (8 digits). From abroad the IBAN.
- **India:** inside the country also the UPI ID, written like name@bank.
- **Russia:** inside the country BIK (9 digits), account (20 digits) and correspondent account (20 digits).

## The BIC

8 or 11 characters: 4 for the bank, 2 letters for the country, 2 for the place, and 3 for the branch. Eight characters or an
ending XXX mean the head office. The country in the BIC and the country of the account should be the same; if not, ask.
