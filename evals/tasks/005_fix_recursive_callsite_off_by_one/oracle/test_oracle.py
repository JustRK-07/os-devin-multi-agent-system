import unittest
from search.bisect import find


class Held(unittest.TestCase):
    def test_exhaustive(self):
        for n in range(0, 40):
            values = [2 * i for i in range(n)]
            for t in range(-1, 2 * n + 1):
                self.assertEqual(find(values, t), values.index(t) if t in values else -1)

    def test_stays_logarithmic(self):
        self.assertEqual(find(range(10**12), 10**12 - 1), 10**12 - 1)
