---
name: decision-matrix
description: "Compares options with weighted criteria and shows how solid the result is, naming the weight that would change the winner. Use to choose a supplier, tool, job, flat, school, city or idea."
---

# Decision matrix

`scripts/decide.py` ranks the options and then tests the ranking. Python 3.9+, no packages.

## Steps

1. Ask what matters for this decision. Aim for three to seven criteria that do not overlap. Any deal-breaker is not a
   criterion: remove options that fail it first.
2. Let the user give each criterion a weight from 1 to 10 **before** scoring, and score every option in a table (Excel or CSV):
   `criterion, weight, better, Option A, Option B`. For real numbers such as price or minutes write them as they are, with
   the same currency and unit in one row, and put `low` or `high` in `better`. Without `better`, use scores from 1 to 10.
3. Run `python scripts/decide.py matrix.csv`.
4. Report the winner together with its weak spot: "A wins unless price matters more than 7.2". If the gap is small, say
   that it is nearly a tie.
5. Ask whether the result feels wrong. If it does, a criterion is missing or a weight is not honest; that is useful to
   find out.

The user decides. Do not change weights to reach a result.
