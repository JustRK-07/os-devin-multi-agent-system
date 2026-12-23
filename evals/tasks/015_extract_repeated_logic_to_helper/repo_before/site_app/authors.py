"""Authors URLs."""
import re


def author_url(name):
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return f"/by/{slug}/"
