import unittest
from resilience.retry import retry


class RetryTests(unittest.TestCase):
    def test_recovers(self):
        outcomes = iter([OSError(), OSError(), "ok"])
        slept = []

        def fn():
            value = next(outcomes)
            if isinstance(value, Exception):
                raise value
            return value

        self.assertEqual(retry(fn, sleep=slept.append), "ok")
        self.assertEqual(slept, [0.1, 0.2])

    def test_bad_attempts(self):
        with self.assertRaises(ValueError):
            retry(lambda: 1, attempts=0)
