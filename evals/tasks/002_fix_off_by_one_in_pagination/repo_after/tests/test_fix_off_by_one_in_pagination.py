import unittest
from store.pagination import Paginator


class PaginatorTests(unittest.TestCase):
    def test_full_page(self):
        self.assertEqual(Paginator(range(10), 5).page(1), [0, 1, 2, 3, 4])

    def test_exact_multiple(self):
        self.assertEqual(Paginator(range(10), 5).page_count, 2)

    def test_partial_last_page(self):
        self.assertEqual(Paginator(range(7), 5).page(2), [5, 6])

    def test_rejects_page_zero(self):
        with self.assertRaises(ValueError):
            Paginator([1]).page(0)
