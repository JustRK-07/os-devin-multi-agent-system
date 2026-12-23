import unittest
from store.basket import Basket


class BasketTests(unittest.TestCase):
    def test_independent(self):
        first, second = Basket(), Basket()
        first.add("a")
        self.assertEqual(second.count(), 0)

    def test_count(self):
        self.assertEqual(Basket([("x", 2)]).add("y", 3).count(), 5)
