"""Calendar interval arithmetic."""


def merge(intervals):
    """Merge overlapping or touching intervals."""
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
        else:
            merged.append((start, end))
    return merged


def free_slots(busy, start, end, minimum=1):
    """Gaps of at least minimum inside the window."""
    slots, cursor = [], start
    for busy_start, busy_end in merge(busy):
        gap_end = min(busy_start, end)
        if gap_end - cursor >= minimum:
            slots.append((cursor, gap_end))
        cursor = max(cursor, busy_end)
    if end - cursor >= minimum:
        slots.append((cursor, end))
    return slots
