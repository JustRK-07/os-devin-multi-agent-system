"""Invoice rendering."""


def line(name, quantity, price):
    return "%-10s%3d x %8.2f" % (name, quantity, price)


def footer(total, paid_percent):
    return "TOTAL %.2f (%.0f%% paid)" % (total, paid_percent)


def render(rows, paid_percent=0):
    total = sum(q * p for _, q, p in rows)
    return "\n".join([line(*row) for row in rows] + [footer(total, paid_percent)])
