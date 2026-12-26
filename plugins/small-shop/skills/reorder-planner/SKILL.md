---
name: reorder-planner
description: "Tells a shop what to reorder, when and how much, from its own sales history, delivery time and current stock. Use to avoid empty shelves or too much stock, for a shop, café, pharmacy or online store."
---

# Reorder planner

`scripts/reorder.py` turns a sales export into an order list. Python 3.9+, no packages.

## Steps

1. Ask for two tables, as Excel, OpenDocument or CSV files, or as two sheets of one file (`shop.xlsx#Sales`):
   - sales: `date, product, quantity`, one row per sale or per day; three months or more is good
   - stock: `product, stock`, and optionally `on_order` and `lead_days`
   - other names work with `--columns "date=Datum, product=Artikel, quantity=Menge, stock=Bestand"`
2. Ask how many days a delivery takes, in the bad case rather than the good one.
3. Run `python scripts/reorder.py sales.csv --stock stock.csv --lead-days 7 --cover-days 30`. Dates can be in the form
   of any country; add `--month-first` for 12/31/2026 if the script says it cannot tell. `-o order.xlsx` saves the list.
4. Start with products marked ORDER NOW, sorted by how few days are left.
5. Before the user orders, ask about what the past cannot show: a coming holiday, a season that is ending, a supplier's
   minimum order.

`--service 95` means the stock should last through a delivery 95 times out of 100. A higher value ties up more money.

## Limits

Days without stock look like days without sales and make a product seem slower than it is; ask about them. Products with
under 14 days of history or fewer than 5 sales are marked as too little data.
