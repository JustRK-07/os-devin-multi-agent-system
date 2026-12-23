"""Shopping basket."""


class Basket:
    def __init__(self, items=None):
        self.items = list(items) if items is not None else []

    def add(self, sku, quantity=1):
        if quantity < 1:
            raise ValueError("quantity must be positive")
        self.items.append((sku, quantity))
        return self

    def count(self):
        return sum(q for _, q in self.items)
