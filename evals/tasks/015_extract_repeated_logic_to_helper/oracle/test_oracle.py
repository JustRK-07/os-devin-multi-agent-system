import ast
import unittest
from pathlib import Path
from unittest import mock
from site_app import authors, posts, tags


class Held(unittest.TestCase):
    def test_no_duplicate_rule(self):
        for module in (authors, posts, tags):
            tree = ast.parse(Path(module.__file__).read_text())
            names = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
            self.assertNotIn("re", names, module.__name__)

    def test_helper_is_used(self):
        for module, fn in ((authors, "author_url"), (posts, "post_url"), (tags, "tag_url")):
            source = Path(module.__file__).read_text()
            self.assertIn("slugify(", source)
            self.assertTrue(getattr(module, fn)("X y").endswith("/x-y/"))
