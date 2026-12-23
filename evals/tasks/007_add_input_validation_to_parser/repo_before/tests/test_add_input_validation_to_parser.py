import unittest
from timing.duration import parse_duration


class DurationTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(parse_duration("1h30m"), 5400)
        self.assertEqual(parse_duration("45s"), 45)

    def test_invalid(self):
        for bad in ("", "abc", "10x", "h", "1h1h", "30m1h", "5m "):
            with self.subTest(bad), self.assertRaises(ValueError):
                parse_duration(bad)
