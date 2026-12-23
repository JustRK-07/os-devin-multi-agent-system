"""Failure taxonomy, a deterministic classifier, and the ground-truth matcher."""
from __future__ import annotations

import re

FAMILIES = {
    'logic_error': {'off_by_one', 'index_error', 'key_error', 'value_error', 'wrong_api',
                    'incomplete_fix', 'assertion_mismatch'},
    'type_error': {'type_error', 'attribute_error', 'name_error'},
    'import_error': {'import_error'},
    'syntax_error': {'syntax_error'},
    'runtime_kill': {'infinite_loop', 'timeout', 'recursion_error'},
    'scope_error': {'out_of_scope_edit'},
    'infrastructure': {'test_not_run', 'other'},
}
FAILURE_CLASSES = frozenset().union(*FAMILIES.values())

# Order matters: the most specific signal in the output wins.
_SIGNALS = [
    ('timeout', r'\bTIMEOUT\b'),
    ('syntax_error', r'\b(?:SyntaxError|IndentationError)\b'),
    ('import_error', r'\b(?:ImportError|ModuleNotFoundError)\b'),
    ('recursion_error', r'\bRecursionError\b'),
    ('name_error', r'\b(?:NameError|UnboundLocalError)\b'),
    ('attribute_error', r'\bAttributeError\b'),
    ('type_error', r'\bTypeError\b'),
    ('key_error', r'\bKeyError\b'),
    ('index_error', r'\bIndexError\b'),
    ('assertion_mismatch', r'\bAssertionError\b'),
    ('value_error', r'\bValueError\b'),
    ('test_not_run', r'\b(?:Ran 0 tests|NO TESTS RAN)\b'),
]


def classify_output(output: str) -> str:
    """Classify test output by its exception names. A baseline, not a diagnosis."""
    for name, pattern in _SIGNALS:
        if re.search(pattern, output):
            return name
    return 'other'


def family_of(name: str) -> str | None:
    return next((f for f, members in FAMILIES.items() if name in members), None)


def match(predicted: str | None, truth: str | None) -> str:
    """Return exact, family, wrong, or n/a."""
    if not predicted or not truth:
        return 'n/a'
    if predicted == truth:
        return 'exact'
    family = family_of(predicted)
    return 'family' if family and family == family_of(truth) else 'wrong'
