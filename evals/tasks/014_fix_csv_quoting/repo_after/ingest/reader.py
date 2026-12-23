"""CSV ingestion."""
import csv
import io


def read(text):
    """Return one dict per data row."""
    return list(csv.DictReader(io.StringIO(text, newline="")))
