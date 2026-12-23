"""Layered configuration."""
import copy


def merge(base, override):
    """Return base overlaid with override."""
    result = copy.deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return result


def load(*layers):
    """Later layers win."""
    result = {}
    for layer in layers:
        result = merge(result, layer)
    return result
