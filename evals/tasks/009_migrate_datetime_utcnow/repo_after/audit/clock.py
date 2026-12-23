"""UTC timestamps for the audit log."""
from datetime import datetime, timezone


def now():
    return datetime.now(timezone.utc)


def from_epoch(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc)


def to_iso(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")
