"""Posts URLs."""
import re


def post_url(title):
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return f"/posts/{slug}/"
