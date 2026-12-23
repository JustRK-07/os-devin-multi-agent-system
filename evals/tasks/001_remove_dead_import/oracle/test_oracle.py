import unittest
from reports import summary


class Held(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(summary.summarize([]), "no orders")

    def test_names_gone(self):
        for name in ("json", "os", "defaultdict"):
            self.assertFalse(hasattr(summary, name), name)
