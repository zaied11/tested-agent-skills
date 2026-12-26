---
name: recipe-scaler
description: "Scales a recipe to more or fewer servings or to another pan size, with kitchen-friendly fractions and warnings for salt, yeast and eggs. Use to double or halve a recipe, or for تعديل مقادير الوصفة."
---

# Recipe scaler

`scripts/scale.py` multiplies the amounts and rounds them to something a kitchen can measure. Python 3.9+, no packages.

## Steps

1. Save the ingredients in a text file, one per line, with the amount first: `1 1/2 cups flour`, `200 g butter`,
   `نصف كوب سكر`.
2. Run one of these:
   - `python scripts/scale.py recipe.txt --servings 4 10`
   - `python scripts/scale.py recipe.txt --pan 20 26` for round pans by diameter, or `--pan 20x30 25x35`
   - `python scripts/scale.py recipe.txt --factor 0.5`
3. Give the user the new list. Repeat the warnings: strong seasonings and raising agents do not scale evenly, so start
   lower and adjust.
4. Say that oven temperature stays the same and that the time changes with thickness, not with the number of servings.

## Limits

Lines without an amount are kept as they are and marked. Pan scaling assumes the same depth. It does not convert between
weight and volume, because that depends on the ingredient.
