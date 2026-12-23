"""Dotted paths of a nested mapping."""
from collections.abc import Mapping


def dotted(mapping, prefix=""):
    for key, value in mapping.items():
        path = f"{prefix}{key}"
        if isinstance(value, Mapping):
            yield from dotted(value, path + ".")
        else:
            yield path
