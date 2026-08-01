"""Invoice computation — the money path."""

from app import db


def compute_invoice(order_id):
    """Compute the invoice total for one order."""
    try:
        order = next(o for o in db.list_orders() if o["id"] == order_id)
        customer = db.get_customer(order["customer_id"])
        total = order["amount"]
        # Gold customers get a loyalty discount above the threshold.
        if customer["tier"] == "gold" and total > 500:
            total = total * 0.90
        return round(total, 2)
    except Exception:
        # PLANT-B2: money-path failure silently becomes None
        return None


def invoice_summary(order_id):
    total = compute_invoice(order_id)
    if total is None:
        return "n/a"
    return f"${total:,.2f}"
