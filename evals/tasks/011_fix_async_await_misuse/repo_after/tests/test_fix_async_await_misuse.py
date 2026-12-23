import asyncio
import unittest
from net.fetch import fetch_all, total_size


async def echo(url):
    await asyncio.sleep(0)
    return url.upper()


class FetchTests(unittest.TestCase):
    def test_results(self):
        self.assertEqual(asyncio.run(fetch_all(echo, ["a", "b"])), ["A", "B"])

    def test_size(self):
        self.assertEqual(asyncio.run(total_size(echo, ["ab", "c"])), 3)
