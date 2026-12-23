import unittest
from site_app import authors, posts, tags
from site_app.text import slugify


class SlugTests(unittest.TestCase):
    def test_helper(self):
        self.assertEqual(slugify("  Hello, World! "), "hello-world")

    def test_urls(self):
        self.assertEqual(posts.post_url("A  B"), "/posts/a-b/")
        self.assertEqual(tags.tag_url("C++"), "/tags/c/")
        self.assertEqual(authors.author_url("Ada L."), "/by/ada-l/")
