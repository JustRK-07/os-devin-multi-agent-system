import ast
import unittest
from pathlib import Path

from reports import summary


class SummaryTests(unittest.TestCase):
    def test_behaviour(self):
        orders = [{"amount": "0.10"}, {"amount": "0.20"}]
        self.assertEqual(summary.summarize(orders), "2 orders, total 0.30")

    def test_only_needed_imports(self):
        tree = ast.parse(Path(summary.__file__).read_text())
        imports = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
        self.assertEqual(len(imports), 1)
