import unittest
from resilience.retry import retry


class Held(unittest.TestCase):
    def run_failing(self, exc, **kw):
        calls, slept = [], []

        def fn():
            calls.append(1)
            raise exc
        with self.assertRaises(type(exc)) as ctx:
            retry(fn, sleep=slept.append, **kw)
        self.assertIs(ctx.exception, exc)
        return len(calls), len(slept)

    def test_no_sleep_after_last(self):
        self.assertEqual(self.run_failing(OSError("x"), attempts=4), (4, 3))

    def test_other_errors_immediate(self):
        self.assertEqual(self.run_failing(KeyError("x")), (1, 0))

    def test_custom_retry_on(self):
        self.assertEqual(self.run_failing(KeyError("x"), retry_on=(KeyError,)), (3, 2))
