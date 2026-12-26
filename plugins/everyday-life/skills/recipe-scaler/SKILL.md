---
name: recipe-scaler
description: "Scales a recipe to more or fewer servings or another pan size, in about 30 languages, with kitchen-friendly fractions and warnings for salt, yeast and eggs. Use to double or halve a recipe or adapt it to a pan."
---

# Recipe scaler

`scripts/scale.py` multiplies the amounts and rounds them to something a kitchen can measure. Python 3.9+, no packages.

## Steps

1. Save the ingredients in a text file, one per line, in the language of the recipe. The amount can stand first, as in
   `1 1/2 cups flour`, `0,5 l Milch` or `mezzo bicchiere d'olio`, or last, as in `Мука: 200 г`, `नमक 1 चम्मच` or
   `醤油 大さじ2`.
2. Run one of these:
   - `python scripts/scale.py recipe.txt --servings 4 10`
   - `python scripts/scale.py recipe.txt --pan 20 26` for round pans by diameter, or `--pan 20x30 25x35`
   - `python scripts/scale.py recipe.txt --factor 0.5`
   - `python scripts/scale.py recipe.txt --metric` for an American recipe: cups, ounces, pounds, inches and °F in ml, g, cm
     and °C. It can stand together with one of the others.
3. Give the user the new list. Repeat the warnings: strong seasonings and raising agents do not scale evenly, so start
   lower and adjust.
4. Say that oven temperature stays the same and that the time changes with thickness, not with the number of servings.

Pan sizes can be in centimeters or inches, as long as both are the same. Decimal commas and native digits stay as they are.

## Limits

Lines without an amount are kept as they are and marked. Pan scaling assumes the same depth. A cup of flour becomes 240 ml
and not grams, because the weight depends on the ingredient; look it up when the user wants to weigh. `--metric` takes a cup
as 240 ml (USA). A Japanese cup is 200 ml, a British or Australian one 250 ml.
