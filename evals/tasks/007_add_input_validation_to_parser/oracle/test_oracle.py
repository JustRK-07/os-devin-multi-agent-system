import unittest
from timing.duration import parse_duration


class Held(unittest.TestCase):
    def test_more_invalid(self):
        for bad in (" 5m", "5", "-5m", "1.5h", "5m\n", "1s1m", "1h 5m"):
            with self.subTest(bad), self.assertRaises(ValueError):
                parse_duration(bad)

    def test_more_valid(self):
        self.assertEqual(parse_duration("0s"), 0)
        self.assertEqual(parse_duration("100h0m1s"), 360001)
