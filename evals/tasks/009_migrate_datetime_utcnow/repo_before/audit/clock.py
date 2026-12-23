"""UTC timestamps for the audit log."""
from datetime import datetime


def now():
    return datetime.utcnow()


def from_epoch(seconds):
    return datetime.utcfromtimestamp(seconds)


def to_iso(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")
