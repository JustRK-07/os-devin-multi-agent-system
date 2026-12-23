import unittest
from ingest.reader import read


class Held(unittest.TestCase):
    def test_escaped_quote(self):
        self.assertEqual(read('a\n"x ""y"""\n'), [{"a": 'x "y"'}])

    def test_embedded_newline(self):
        self.assertEqual(read('a,b\n"1\n2",3\n'), [{"a": "1\n2", "b": "3"}])

    def test_header_only(self):
        self.assertEqual(read("a,b\n"), [])
