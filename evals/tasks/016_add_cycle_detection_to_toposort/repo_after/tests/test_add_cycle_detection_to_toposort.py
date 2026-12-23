import unittest
from planner.order import CycleError, order


class OrderTests(unittest.TestCase):
    def test_order(self):
        self.assertEqual(order({"app": ["lib"], "lib": ["core"], "core": []}), ["core", "lib", "app"])

    def test_cycle(self):
        with self.assertRaises(CycleError) as ctx:
            order({"a": ["b"], "b": ["a"]})
        self.assertEqual(ctx.exception.cycle[0], ctx.exception.cycle[-1])
