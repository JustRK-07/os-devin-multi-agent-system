"""Tab-separated export."""
import sys


def render(rows):
    lines = []
    print("DEBUG rows", rows)
    for row in rows:
        print("row ->", row)
        lines.append("\t".join(str(c) for c in row))
    return "\n".join(lines) + "\n"


def emit(rows, stream=None):
    (stream or sys.stdout).write(render(rows))
