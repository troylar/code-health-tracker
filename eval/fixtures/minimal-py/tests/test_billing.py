from app import billing


def test_invoice_smoke():
    # Weak on purpose (fixture texture): asserts existence, not correctness.
    assert billing.compute_invoice(10) is not None
