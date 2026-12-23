"""Retry helpers."""


def delays(attempts, base_delay):
    """Backoff schedule between attempts."""
    return [base_delay * 2 ** n for n in range(attempts - 1)]
