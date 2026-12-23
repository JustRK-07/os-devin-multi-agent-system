"""CSV ingestion."""


def read(text):
    """Return one dict per data row."""
    header, *rows = text.splitlines()
    names = header.split(",")
    return [dict(zip(names, row.split(","))) for row in rows]
