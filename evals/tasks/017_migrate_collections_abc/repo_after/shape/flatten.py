"""Flatten nested iterables."""
from collections.abc import Iterable


def flatten(value):
    for item in value:
        if isinstance(item, Iterable) and not isinstance(item, (str, bytes)):
            yield from flatten(item)
        else:
            yield item
