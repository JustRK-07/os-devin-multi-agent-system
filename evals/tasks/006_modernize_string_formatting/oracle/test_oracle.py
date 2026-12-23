import unittest
from text import invoice


class Held(unittest.TestCase):
    def test_percent_sign_survives(self):
        self.assertEqual(invoice.footer(7, 50), "TOTAL 7.00 (50% paid)")

    def test_render(self):
        self.assertEqual(invoice.render([("tea", 2, 3.5)], 100),
                         "tea         2 x     3.50\nTOTAL 7.00 (100% paid)")
