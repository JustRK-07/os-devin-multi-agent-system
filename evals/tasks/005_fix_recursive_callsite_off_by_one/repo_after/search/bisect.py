"""Recursive binary search on a sorted list."""


def _find(values, target, low, high):
    if low > high:
        return -1
    mid = (low + high) // 2
    if values[mid] == target:
        return mid
    if values[mid] < target:
        return _find(values, target, mid + 1, high)
    return _find(values, target, low, mid - 1)


def find(values, target):
    """Return an index of target in sorted values, or -1."""
    return _find(values, target, 0, len(values) - 1)
