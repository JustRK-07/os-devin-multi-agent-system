"""Posts URLs."""
from site_app.text import slugify


def post_url(title):
    return f"/posts/{slugify(title)}/"
