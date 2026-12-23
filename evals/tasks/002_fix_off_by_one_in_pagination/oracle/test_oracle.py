import unittest
from store.pagination import Paginator


class Held(unittest.TestCase):
    def test_every_item_exactly_once(self):
        for n in range(0, 23):
            for size in range(1, 8):
                p = Paginator(range(n), size)
                seen = [x for i in range(1, p.page_count + 1) for x in p.page(i)]
                self.assertEqual(seen, list(range(n)), (n, size))

    def test_empty(self):
        self.assertEqual(Paginator([], 5).page_count, 0)
        self.assertFalse(Paginator([], 5).has_next(1))
