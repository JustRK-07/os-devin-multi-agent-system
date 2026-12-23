"""Authors URLs."""
from site_app.text import slugify


def author_url(name):
    return f"/by/{slugify(name)}/"
