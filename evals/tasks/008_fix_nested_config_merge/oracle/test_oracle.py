import unittest
from conf.merge import merge


class Held(unittest.TestCase):
    def test_inputs_unmodified(self):
        base, over = {"a": {"b": {"c": 1}}}, {"a": {"b": {"d": [1]}}}
        got = merge(base, over)
        got["a"]["b"]["d"].append(2)
        got["a"]["b"]["c"] = 9
        self.assertEqual((base, over), ({"a": {"b": {"c": 1}}}, {"a": {"b": {"d": [1]}}}))

    def test_type_change(self):
        self.assertEqual(merge({"a": {"b": 1}}, {"a": 5}), {"a": 5})
        self.assertEqual(merge({"a": 5}, {"a": {"b": 1}}), {"a": {"b": 1}})
