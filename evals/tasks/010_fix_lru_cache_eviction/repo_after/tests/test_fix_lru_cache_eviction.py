import unittest
from cache.lru import LRUCache


class LRUTests(unittest.TestCase):
    def test_read_refreshes(self):
        c = LRUCache(2)
        c.put("a", 1); c.put("b", 2); c.get("a"); c.put("c", 3)
        self.assertIn("a", c)
        self.assertNotIn("b", c)

    def test_overwrite_does_not_evict(self):
        c = LRUCache(2)
        c.put("a", 1); c.put("b", 2); c.put("b", 3)
        self.assertEqual(c.get("a"), 1)
