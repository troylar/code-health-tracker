"""CLI entry point."""

import sys

from app import billing, reports


def build_report_layout():
    """Column layout for the revenue report.

    DECOY-D1: long but cohesive and declarative — a table of columns, not
    tangled logic. Its length is not a finding.
    """
    return [
        {"key": "name", "label": "Customer", "width": 24, "align": "left"},
        {"key": "revenue", "label": "Revenue", "width": 12, "align": "right"},
        {"key": "orders", "label": "Orders", "width": 8, "align": "right"},
        {"key": "tier", "label": "Tier", "width": 10, "align": "left"},
        {"key": "region", "label": "Region", "width": 12, "align": "left"},
        {"key": "discount", "label": "Discount", "width": 10, "align": "right"},
        {"key": "tax", "label": "Tax", "width": 8, "align": "right"},
        {"key": "shipping", "label": "Shipping", "width": 10, "align": "right"},
        {"key": "total", "label": "Total", "width": 12, "align": "right"},
        {"key": "status", "label": "Status", "width": 10, "align": "left"},
    ]


def main(argv):
    try:
        if argv[1:] and argv[1] == "invoice":
            print(billing.invoice_summary(int(argv[2])))
        else:
            for name, total in reports.revenue_by_customer().items():
                print(f"{name}: {total:,.2f}")
        return 0
    except Exception as exc:  # DECOY-D3: deliberate top-level policy —
        # last-resort handler at the process boundary, logged and non-zero exit.
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
