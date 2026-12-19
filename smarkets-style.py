"""
Smarkets-style practice: 60 minutes, Python.
Rules for yourself: talk out loud, clarify first, state complexity, test edge cases.
Suggested split: Q1 ~20 min, Q2 ~25 min, last ~10 min for edge cases and "what I'd improve".

Run your solution with:  python practice.py
(Write your code in the two functions below. Don't open solution.py until you've tried.)
"""

# ---------------------------------------------------------------- Q1
# You receive raw order records from a feed. Some are messy.
#
# 
#   {"order_id": "A1", "customer": "alice", "status": "completed",
#    "quantity": 2, "unit_price": 9.99, "currency": "GBP"}
#
# Write summarise_orders(orders, top_n=None) that returns:
#   {"totals": [(customer, total), ...], "skipped": <int>}
#
# - Only count orders whose status is "completed". -> list comprehension or going through loop
# - total = sum of quantity * unit_price per customer, rounded to 2dp.
# - totals sorted by total descending, ties broken by customer name ascending.
# - If top_n is given, return only the top_n customers.
# - Invalid records are skipped and counted in "skipped": missing fields,
#   non-numeric or negative quantity/price, quantity of 0.
#   (Non-completed but otherwise valid orders are NOT "skipped", just ignored.)
# - Ignore currency for Q1 (assume everything is GBP).
#
# Questions to ask the interviewer before coding: duplicates of order_id?
# float vs Decimal for money? input size (does it fit in memory)?

"""
validate the data
filter the records with completed only 
aggregate by customer
sort customers
apply top_n

"""
from decimal import Decimal

from collections import defaultdict
from decimal import Decimal


# Filters out inconsistent data
def parse_order(order):
    required_fields = [
        "order_id",
        "customer",
        "status",
        "quantity",
        "unit_price",
        "currency"
    ]

    # Check that order is a dictionary and has all required fields
    if not isinstance(order, dict):
        return None

    if not all(field in order for field in required_fields):
        return None  

    quantity = order["quantity"]
    unit_price = order["unit_price"]

    # Reject booleans and non-numeric values
    numeric_types = (int, float, Decimal)

    if isinstance(quantity, bool) or not isinstance(quantity, numeric_types):
        return None

    if isinstance(unit_price, bool) or not isinstance(unit_price, numeric_types):
        return None

    try:
        quantity = Decimal(str(quantity))
        unit_price = Decimal(str(unit_price))
    except (ValueError, TypeError):
        return None

    # Reject infinity and NaN
    if not quantity.is_finite() or not unit_price.is_finite():
        return None

    # Quantity must be positive; price cannot be negative
    if quantity <= 0 or unit_price < 0:
        return None

    return order


def summarise_orders(orders, top_n=None):
    totals = defaultdict(Decimal)
    skipped = 0

    for order in orders:
        parsed = parse_order(order)

        # Invalid record
        if parsed is None:
            skipped += 1
            continue

        # Ignore valid but non-completed orders
        if parsed["status"] != "completed":
            continue

        customer = parsed["customer"]
        quantity = Decimal(str(parsed["quantity"]))
        unit_price = Decimal(str(parsed["unit_price"]))

        amount = quantity * unit_price

        totals[customer] += amount

    # Sort by total descending, customer ascending
    sorted_totals = sorted(
        totals.items(),
        key=lambda item: (-item[1], item[0])
    )

    # Apply top_n
    if top_n is not None:
        if top_n < 0:
            raise ValueError("top_n cannot be negative")
        sorted_totals = sorted_totals[:top_n]

    # Round monetary values to 2 decimal places
    sorted_totals = [
        (customer, float(total.quantize(Decimal("0.01"))))
        for customer, total in sorted_totals
    ]

    return {
        "totals": sorted_totals,
        "skipped": skipped
    }
