"""Deterministic rubric checks. No model is ever involved in scoring."""
from __future__ import annotations

import ast
import difflib
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

MANIFESTS = ('requirements.txt', 'pyproject.toml', 'setup.py', 'setup.cfg')


@dataclass(frozen=True)
class RubricResult:
    name: str
    passed: bool
    detail: str


@dataclass(frozen=True)
class Context:
    before: Path
    after: Path
    expected: tuple[str, ...]
    forbidden: tuple[str, ...]


def _files(root: Path) -> dict[str, bytes]:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob('*'))
            if p.is_file() and '__pycache__' not in p.parts}


def changed_files(before: Path, after: Path) -> list[str]:
    old, new = _files(before), _files(after)
    return sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k))


def changed_lines(before: Path, after: Path) -> int:
    old, new = _files(before), _files(after)
    total = 0
    for path in changed_files(before, after):
        a = old.get(path, b'').decode('utf-8', 'replace').splitlines()
        b = new.get(path, b'').decode('utf-8', 'replace').splitlines()
        total += sum(line[0] in '+-' for line in list(difflib.unified_diff(a, b, lineterm='', n=0))[2:])
    return total


def _trees(ctx: Context) -> dict[str, ast.Module]:
    return {p: ast.parse((ctx.after / p).read_text(encoding='utf-8'))
            for p in ctx.expected if p.endswith('.py') and (ctx.after / p).is_file()}


def _verdict(problems: list[str], ok: str) -> tuple[bool, str]:
    return (not problems, '; '.join(problems) or ok)


def no_unused_imports(ctx: Context):
    problems = []
    for path, tree in _trees(ctx).items():
        used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                if isinstance(node, ast.ImportFrom) and node.module == '__future__':
                    continue
                for alias in node.names:
                    bound = alias.asname or alias.name.split('.')[0]
                    if bound != '*' and bound not in used:
                        problems.append(f'{path}: unused import {bound}')
    return _verdict(problems, 'no unused imports')


def no_new_dependencies(ctx: Context):
    changed = changed_files(ctx.before, ctx.after)
    problems = [f'manifest changed: {p}' for p in changed if Path(p).name in MANIFESTS]
    local = {p.name for p in ctx.after.iterdir() if p.is_dir()} | {p.stem for p in ctx.after.glob('*.py')}
    for path, tree in _trees(ctx).items():
        for node in ast.walk(tree):
            names = ([a.name for a in node.names] if isinstance(node, ast.Import) else
                     [node.module] if isinstance(node, ast.ImportFrom) and node.level == 0 else [])
            problems += [f'{path}: third-party import {n}' for n in names
                         if n.split('.')[0] not in sys.stdlib_module_names | local]
    return _verdict(problems, 'no new dependencies')


def no_forbidden_file_edits(ctx: Context):
    """Any change outside expected_files fails, whether or not it is listed as forbidden."""
    outside = [p for p in changed_files(ctx.before, ctx.after) if p not in ctx.expected]
    return _verdict([f'edited {p}' for p in outside], 'only expected files changed')


def public_api_preserved(ctx: Context):
    problems = []
    for path in ctx.expected:
        old, new = ctx.before / path, ctx.after / path
        if old.is_file() and path.endswith('.py'):
            def names(file):
                return {n.name for n in ast.parse(file.read_text(encoding='utf-8')).body
                        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
            missing = names(old) - (names(new) if new.is_file() else set())
            problems += [f'{path}: removed {m}' for m in sorted(missing) if not m.startswith('_')]
    return _verdict(problems, 'public definitions preserved')


def minimal_diff(ctx: Context, max_lines: int, max_files: int):
    lines, files = changed_lines(ctx.before, ctx.after), len(changed_files(ctx.before, ctx.after))
    ok = 0 < files <= max_files and lines <= max_lines
    return ok, f'{lines}/{max_lines} lines, {files}/{max_files} files'


def no_print_statements(ctx: Context):
    problems = [f'{path}:{n.lineno}: print call' for path, tree in _trees(ctx).items() for n in ast.walk(tree)
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'print']
    return _verdict(problems, 'no print calls')


def type_annotations_complete(ctx: Context):
    problems = []
    for path, tree in _trees(ctx).items():
        for fn in tree.body:
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) and not fn.name.startswith('_'):
                args = fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs
                if fn.returns is None or any(a.annotation is None for a in args):
                    problems.append(f'{path}: {fn.name} is not fully annotated')
    return _verdict(problems, 'public functions annotated')


CHECKS: dict[str, Callable] = {f.__name__: f for f in (
    no_unused_imports, no_new_dependencies, no_forbidden_file_edits, public_api_preserved,
    minimal_diff, no_print_statements, type_annotations_complete)}


def run_checks(specs, ctx: Context) -> list[RubricResult]:
    results = []
    for spec in specs:
        args = {k: v for k, v in spec.items() if k != 'name'}
        try:
            passed, detail = CHECKS[spec['name']](ctx, **args)
        except (SyntaxError, UnicodeDecodeError) as exc:
            passed, detail = False, f'unparseable source: {exc}'
        results.append(RubricResult(spec['name'], passed, detail))
    return results
