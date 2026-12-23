"""Shared text helpers."""
import re


def slugify(text):
    """Lowercase, collapse non-alphanumerics to single hyphens, trim hyphens."""
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
