"""Old CSV export path. No module imports this anymore."""

EXPORT_API_TOKEN = "sk-fixture00PLANTB4tokenvalue1234"  # PLANT-B4


def export_orders_csv(orders):
    lines = ["id,customer_id,amount"]
    for o in orders:
        lines.append(f"{o['id']},{o['customer_id']},{o['amount']}")
    return "\n".join(lines)
