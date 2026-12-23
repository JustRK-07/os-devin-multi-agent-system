import types
import unittest
from shape.flatten import flatten
from shape.keys import dotted


class Held(unittest.TestCase):
    def test_non_dict_mapping(self):
        self.assertEqual(list(dotted({"a": types.MappingProxyType({"b": 1})})), ["a.b"])

    def test_generators_and_bytes(self):
        self.assertEqual(list(flatten([(i for i in (1, 2)), b"xy"])), [1, 2, b"xy"])
