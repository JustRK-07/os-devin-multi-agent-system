import unittest
from datetime import datetime, timezone
from audit import clock


class ClockTests(unittest.TestCase):
    def test_comparable_with_aware(self):
        self.assertLessEqual(clock.from_epoch(0), datetime.now(timezone.utc))

    def test_iso(self):
        self.assertEqual(clock.to_iso(clock.from_epoch(0)), "1970-01-01T00:00:00Z")
