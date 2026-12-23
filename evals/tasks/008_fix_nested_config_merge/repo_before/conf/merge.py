"""Layered configuration."""


def merge(base, override):
    """Return base overlaid with override."""
    result = dict(base)
    result.update(override)
    return result


def load(*layers):
    """Later layers win."""
    result = {}
    for layer in layers:
        result = merge(result, layer)
    return result
