"""Parse compact duration strings such as 1h30m."""
import re

_UNITS = {"h": 3600, "m": 60, "s": 1}


def parse_duration(text):
    """Return the duration in seconds."""
    return sum(int(n) * _UNITS[u] for n, u in re.findall(r"(\d+)([hms])", text))
