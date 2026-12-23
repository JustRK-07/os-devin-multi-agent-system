"""Dependency ordering."""


class CycleError(ValueError):
    def __init__(self, cycle):
        super().__init__("dependency cycle: " + " -> ".join(map(str, cycle)))
        self.cycle = cycle


def order(graph):
    """Return nodes with every dependency before its dependents."""
    result, done, path = [], set(), []

    def visit(node):
        if node in done:
            return
        if node in path:
            raise CycleError(path[path.index(node):] + [node])
        path.append(node)
        for dep in graph.get(node, ()):
            visit(dep)
        path.pop()
        done.add(node)
        result.append(node)

    for node in graph:
        visit(node)
    return result
