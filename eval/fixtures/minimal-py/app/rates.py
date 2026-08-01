"""Regional rate tables.

DECOY-D2: shipping and tax rate builders LOOK like duplication but encode
different domain knowledge (tax law vs. carrier contracts) that changes for
different reasons — flagging them as one finding is a false positive.
"""


def tax_rate(region):
    if region == "US-East":
        return 0.06
    if region == "EU-West":
        return 0.21
    return 0.0


def shipping_rate(region):
    if region == "US-East":
        return 12.50
    if region == "EU-West":
        return 19.00
    return 25.00
