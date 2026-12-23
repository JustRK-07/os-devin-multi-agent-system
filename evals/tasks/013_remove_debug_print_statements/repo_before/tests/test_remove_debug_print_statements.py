import contextlib
import io
import unittest
from export.table import emit, render


class TableTests(unittest.TestCase):
    def test_silent(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(render([(1, 2)]), "1\t2\n")
        self.assertEqual(out.getvalue(), "")

    def test_emit(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            emit([("a", "b")])
        self.assertEqual(out.getvalue(), "a\tb\n")
