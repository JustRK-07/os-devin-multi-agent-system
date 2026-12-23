"""Invoice rendering."""


def line(name, quantity, price):
    return f"{name:<10}{quantity:3d} x {price:8.2f}"


def footer(total, paid_percent):
    return f"TOTAL {total:.2f} ({paid_percent:.0f}% paid)"


def render(rows, paid_percent=0):
    total = sum(q * p for _, q, p in rows)
    return "\n".join([line(*row) for row in rows] + [footer(total, paid_percent)])
