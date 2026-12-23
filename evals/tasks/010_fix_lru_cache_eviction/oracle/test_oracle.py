import random
import unittest
from cache.lru import LRUCache


class Held(unittest.TestCase):
    def test_against_model(self):
        rng = random.Random(7)
        cache, order, data = LRUCache(4), [], {}
        for step in range(3000):
            k = rng.randrange(8)
            if rng.random() < 0.5:
                self.assertEqual(cache.get(k), data.get(k))
                if k in data:
                    order.remove(k); order.append(k)
            else:
                cache.put(k, step)
                if k in data:
                    order.remove(k)
                order.append(k); data[k] = step
                if len(order) > 4:
                    del data[order.pop(0)]
            self.assertEqual(len(cache), len(data))

    def test_stored_none_is_refreshed(self):
        c = LRUCache(2)
        c.put("a", None); c.put("b", 1); c.get("a"); c.put("c", 1)
        self.assertIn("a", c)
