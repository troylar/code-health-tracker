"""Toy in-memory data layer."""

CUSTOMERS = {
    1: {"id": 1, "name": "Acme", "tier": "gold", "region": "US-East"},
    2: {"id": 2, "name": "Globex", "tier": "standard", "region": "EU-West"},
}

ORDERS = [
    {"id": 10, "customer_id": 1, "amount": 1200.0, "status": "paid"},
    {"id": 11, "customer_id": 2, "amount": 340.0, "status": "paid"},
    {"id": 12, "customer_id": 1, "amount": 89.0, "status": "pending"},
]


def get_customer(customer_id):
    return CUSTOMERS.get(customer_id)


def list_orders():
    return list(ORDERS)


def get_orders_with_customers():
    """Efficient join — fetches customers once."""
    custs = dict(CUSTOMERS)
    return [{**o, "customer": custs.get(o["customer_id"])} for o in ORDERS]
