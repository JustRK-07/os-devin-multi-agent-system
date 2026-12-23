"""Retry helpers."""
import time


def delays(attempts, base_delay):
    """Backoff schedule between attempts."""
    return [base_delay * 2 ** n for n in range(attempts - 1)]


def retry(fn, attempts=3, base_delay=0.1, retry_on=(OSError,), sleep=time.sleep):
    """Call fn until it succeeds or attempts run out."""
    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    for delay in delays(attempts, base_delay):
        try:
            return fn()
        except retry_on:
            sleep(delay)
    return fn()
