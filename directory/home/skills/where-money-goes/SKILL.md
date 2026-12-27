---
name: where-money-goes
description: "Sorts the lines of a bank statement into a few clear groups, adds them up with a check, and shows what a normal month costs and what changed. Use to see where the money goes or before making a budget. It counts and does not judge."
---

# Where the money goes

## Steps

1. Ask for the lines: date, text, amount, best of three months. Names, account numbers and balances are not needed. For more than about 150 lines take one
   month, or ask the user for a sum per payee from the spreadsheet: a pivot table does that.
2. Before you sort, count the lines and add up all amounts. This is the check at the end.
3. Leave out, but list: money that only moves between accounts of the user, paying the credit card whose lines are in the list too, and savings. They would be
   counted twice.
4. Take 6 to 12 groups in the language of the user. The table helps. Ask about payees that you do not know: a wrong guess is worse than "not known".
5. Put every line into exactly one group. A refund goes into the group of the purchase, with a minus.
6. Add up each group. Groups + left out + income have to give the sum of step 2. If not, find the line before you show anything.
7. A normal month = sum ÷ number of months. Take things that come once a year, such as an insurance, apart: yearly sum ÷ 12.
8. Show the groups from the largest down, with the share in percent, then the three largest changes between the months. Say what the numbers show. Do not judge
   how somebody lives.
9. If the user wants limits: take the three groups that can be changed, and propose a number for each that is near the average.

## Groups

| Group | Usually in it |
|---|---|
| Home | rent, loan for the home, repairs, furniture |
| Energy and phone | electricity, gas, water, internet, mobile phone |
| Food | supermarkets, market, bakery |
| Eating out | restaurants, cafés, delivery |
| Transport | fuel, tickets, taxi, repair and insurance of the car |
| Health | pharmacy, doctor, health insurance, sport |
| Children and school | school, day care, clothes for children |
| Subscriptions | music, films, storage, newspapers, clubs |
| Shopping | clothes, electronics, gifts |
| Travel and free time | hotel, flight, cinema, hobbies |
| Fees and taxes | bank, authorities, fines |
| Cash | taken out of a machine: nobody knows for what |

## Example

| Date | Text | Amount |
|---|---|---|
| 2 Nov | RENT NOVEMBER | -850.00 |
| 3 Nov | SALARY | +2,400.00 |
| 5 Nov | MARKET HALL | -86.40 |
| 9 Nov | CITY TICKET | -49.00 |
| 12 Nov | TO SAVINGS ACCOUNT | -200.00 |
| 14 Nov | SHOES ONLINE | -79.90 |
| 18 Nov | MARKET HALL | -92.15 |
| 21 Nov | SHOES ONLINE REFUND | +79.90 |
| 27 Nov | CASH MACHINE | -60.00 |

Nine lines, together +1,062.45.

| Group | Sum | Share |
|---|---|---|
| Home | 850.00 | 75% |
| Food | 178.55 | 16% |
| Cash | 60.00 | 5% |
| Transport | 49.00 | 4% |
| Shopping | 0.00 | 0% |
| Spent | 1,137.55 | 100% |

Check: 2,400.00 income - 1,137.55 spent - 200.00 savings = 1,062.45. It fits.

## Limits

Cash and shops that sell everything cannot be split. One month is no normal month. This is a summary and no financial advice.
