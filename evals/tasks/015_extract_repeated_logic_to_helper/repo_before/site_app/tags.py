"""Tags URLs."""
import re


def tag_url(label):
    slug = re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")
    return f"/tags/{slug}/"
