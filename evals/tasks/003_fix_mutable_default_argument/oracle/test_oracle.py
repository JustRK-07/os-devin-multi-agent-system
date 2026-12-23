import unittest
from store.basket import Basket


class Held(unittest.TestCase):
    def test_caller_list_untouched(self):
        mine = [("x", 1)]
        Basket(mine).add("y")
        self.assertEqual(mine, [("x", 1)])

    def test_supplied_empty_list_not_aliased(self):
        mine = []
        Basket(mine).add("y")
        self.assertEqual(mine, [])
