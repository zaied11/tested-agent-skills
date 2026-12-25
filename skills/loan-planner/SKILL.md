---
name: loan-planner
description: "Works out loan payments, total interest, the effect of paying extra, and the true rate behind a flat rate or fees. Use to compare loan or installment offers, or for حساب القرض والأقساط والفائدة الحقيقية."
---

# Loan planner

`scripts/loan.py` computes a loan the way a bank does, month by month, rounded to the cent. Python 3.9+, no packages.

## Steps

1. Ask for the amount, the yearly rate, the number of months, any fee, and whether the rate is flat. A **flat** rate is
   charged on the first amount for the whole term, so its true cost is nearly double what it sounds like.
2. Run it:
   - `python scripts/loan.py --amount 10000 --rate 8 --months 36`
   - `--flat` for a flat rate, `--fee 150` for money kept back or paid at the start
   - `--extra 50` to see what paying more every month saves
   - `--schedule` for every month, `--decimals 0` for money without cents
3. For two offers, run it twice and compare the **true yearly rate** and the total paid, not the monthly payment alone.

Report the numbers and what drives them. Whether to borrow is the user's decision; say that you are not a financial advisor.

## Limits

Fixed rate and equal monthly payments only. No insurance, late fees or early-repayment penalty: ask whether the
contract has them.
