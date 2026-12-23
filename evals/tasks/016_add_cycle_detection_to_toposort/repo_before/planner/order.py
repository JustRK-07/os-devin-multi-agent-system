"""Dependency ordering."""


def order(graph):
    """Return nodes with every dependency before its dependents."""
    result, done = [], set()

    def visit(node):
        if node in done:
            return
        for dep in graph.get(node, ()):
            visit(dep)
        done.add(node)
        result.append(node)

    for node in graph:
        visit(node)
    return result
