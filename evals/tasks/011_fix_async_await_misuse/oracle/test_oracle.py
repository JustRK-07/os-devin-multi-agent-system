import asyncio
import unittest
from net.fetch import fetch_all


class Held(unittest.TestCase):
    def test_limit_and_order(self):
        active = peak = 0

        async def slow(n):
            nonlocal active, peak
            active += 1
            peak = max(peak, active)
            await asyncio.sleep(0.002 * (10 - n))
            active -= 1
            return n

        self.assertEqual(asyncio.run(fetch_all(slow, range(10), limit=3)), list(range(10)))
        self.assertEqual(peak, 3)

    def test_error_propagates(self):
        async def boom(_):
            raise OSError("down")
        with self.assertRaises(OSError):
            asyncio.run(fetch_all(boom, [1]))
