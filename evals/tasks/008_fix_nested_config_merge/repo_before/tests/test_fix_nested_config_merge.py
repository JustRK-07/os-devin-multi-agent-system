import unittest
from conf.merge import load, merge


class MergeTests(unittest.TestCase):
    def test_sibling_kept(self):
        got = merge({"db": {"host": "a", "port": 1}}, {"db": {"port": 2}})
        self.assertEqual(got["db"]["host"], "a")
        self.assertEqual(got["db"]["port"], 2)

    def test_layers(self):
        self.assertEqual(load({"a": 1}, {"a": 2}, {"b": 3}), {"a": 2, "b": 3})
