"""Tags URLs."""
from site_app.text import slugify


def tag_url(label):
    return f"/tags/{slugify(label)}/"
