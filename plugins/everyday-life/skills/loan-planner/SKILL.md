---
name: loan-planner
description: "Works out loan payments, total interest, the effect of paying extra, and the true rate behind a flat rate or fees, in any currency. Use to compare loan or installment offers, or to see what a loan really costs."
---

# Loan planner

`scripts/loan.py` computes a loan the way a bank does, month by month, rounded to the cent. Python 3.9+, no packages.

## Steps

1. Ask for the amount, the yearly rate, the number of months, any fee, and whether the rate is flat. A **flat** rate is
   charged on the first amount for the whole term, so its true cost is nearly double what it sounds like. If the offer
   names a rate per month, multiply it by 12.
2. Run it:
   - `python scripts/loan.py --amount 10000 --rate 8 --months 36`
   - `--flat` for a flat rate, `--fee 150` for money kept back or paid at the start
   - `python scripts/loan.py --payment 300 --rate 8 --months 36` when the user asks how much they can borrow, and
     `python scripts/loan.py --payment 300 --rate 8 --amount 10000` when they ask how long it takes
   - `--extra 50` to see what paying more every month saves
   - `--schedule` prints every month, `--out plan.xlsx --start 2027-02-01` saves them as a table with dates
   - `--decimals 0` for money without cents
3. For two offers, run it twice and compare the **true yearly rate** and the total paid, not the monthly payment alone.

Report the numbers and what drives them. Whether to borrow is the user's decision; say that you are not a financial advisor.

## Limits

Fixed rate and equal monthly payments only. No insurance, taxes, late fees or early-repayment penalty: ask whether the
contract has them. The script prints the yearly rate without and with compounding. The official figure of a country (APR,
CET, CAT, TAEG) uses one of the two and may count more costs.
