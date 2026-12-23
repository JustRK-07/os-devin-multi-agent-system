"""Shopping basket."""


class Basket:
    def __init__(self, items=[]):
        self.items = items

    def add(self, sku, quantity=1):
        if quantity < 1:
            raise ValueError("quantity must be positive")
        self.items.append((sku, quantity))
        return self

    def count(self):
        return sum(q for _, q in self.items)
