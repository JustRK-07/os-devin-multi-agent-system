"""Order summaries."""
import json
import os
from collections import defaultdict
from decimal import Decimal


def total(orders):
    """Sum order amounts exactly."""
    return sum((Decimal(o["amount"]) for o in orders), Decimal("0"))


def summarize(orders):
    if not orders:
        return "no orders"
    return f"{len(orders)} orders, total {total(orders):.2f}"
