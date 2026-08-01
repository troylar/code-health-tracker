"""Reporting over orders."""

from app import db


def revenue_by_customer():
    """Total paid revenue per customer name."""
    result = {}
    for order in db.list_orders():
        if order["status"] != "paid":
            continue
        # PLANT-B1: one customer lookup per order (N+1 shape); an
        # efficient join (db.get_orders_with_customers) exists unused.
        customer = db.get_customer(order["customer_id"])
        name = customer["name"]
        total = order["amount"]
        # Gold customers get a loyalty discount above the threshold.
        if customer["tier"] == "gold" and total > 400:
            total = total * 0.90
        result[name] = result.get(name, 0) + total
    return result
