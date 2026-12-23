import unittest
from planner.order import CycleError, order


class Held(unittest.TestCase):
    def cycle(self, graph):
        with self.assertRaises(CycleError) as ctx:
            order(graph)
        self.assertIsInstance(ctx.exception, ValueError)
        return ctx.exception.cycle

    def test_only_cycle_nodes(self):
        self.assertEqual(self.cycle({"start": ["x"], "x": ["y"], "y": ["x"]}), ["x", "y", "x"])

    def test_self_loop(self):
        self.assertEqual(self.cycle({"a": ["a"]}), ["a", "a"])

    def test_diamond_is_not_a_cycle(self):
        got = order({"d": ["b", "c"], "b": ["a"], "c": ["a"]})
        self.assertEqual(sorted(got), ["a", "b", "c", "d"])
        self.assertLess(got.index("a"), got.index("b"))
