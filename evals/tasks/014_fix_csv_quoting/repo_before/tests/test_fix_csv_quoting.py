import unittest
from ingest.reader import read


class ReaderTests(unittest.TestCase):
    def test_plain(self):
        self.assertEqual(read("a,b\n1,2\n"), [{"a": "1", "b": "2"}])

    def test_quoted_comma(self):
        self.assertEqual(read('n,c\n"Doe, J",x\n'), [{"n": "Doe, J", "c": "x"}])
