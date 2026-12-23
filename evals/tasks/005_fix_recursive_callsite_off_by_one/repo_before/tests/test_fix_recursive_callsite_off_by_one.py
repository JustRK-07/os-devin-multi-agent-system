import unittest
from search.bisect import find


class FindTests(unittest.TestCase):
    def test_last(self):
        self.assertEqual(find([1, 3, 5, 7], 7), 3)

    def test_single(self):
        self.assertEqual(find([4], 4), 0)

    def test_missing(self):
        self.assertEqual(find([1, 3, 5], 4), -1)
