import ast
import unittest
from pathlib import Path
from text import invoice


class InvoiceTests(unittest.TestCase):
    def test_no_percent_formatting(self):
        tree = ast.parse(Path(invoice.__file__).read_text())
        self.assertFalse([n for n in ast.walk(tree) if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Mod)])

    def test_line(self):
        self.assertEqual(invoice.line("tea", 2, 3.5), "tea         2 x     3.50")
