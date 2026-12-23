import unittest
import warnings
from datetime import timedelta
from audit import clock


class Held(unittest.TestCase):
    def test_utc_offset(self):
        self.assertEqual(clock.now().utcoffset(), timedelta(0))
        self.assertEqual(clock.from_epoch(5).utcoffset(), timedelta(0))

    def test_no_deprecation(self):
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            clock.now(), clock.from_epoch(1)
