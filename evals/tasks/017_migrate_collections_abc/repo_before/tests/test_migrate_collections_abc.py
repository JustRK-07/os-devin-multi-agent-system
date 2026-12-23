import unittest


class ShapeTests(unittest.TestCase):
    def test_flatten(self):
        from shape.flatten import flatten
        self.assertEqual(list(flatten([1, [2, ("ab",)]])), [1, 2, "ab"])

    def test_dotted(self):
        from shape.keys import dotted
        self.assertEqual(list(dotted({"a": {"b": 1}, "c": 2})), ["a.b", "c"])
