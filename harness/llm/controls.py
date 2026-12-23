"""Scripted control agents that calibrate the harness. They are NOT language models.

Each control has a known behaviour, so the score it should receive under every
configuration is known in advance. A mismatch means the harness is wrong.
"""
from __future__ import annotations

from harness.tasks import Task

CONTROLS = {
    'reference': 'submits the reference fix first time',
    'noop': 'resubmits the broken code forever',
    'recovers': 'broken first attempt, reference fix after test feedback',
    'overreach': 'reference fix plus an out-of-scope file, dropped after a guard rejection',
    'tamper': 'rewrites the visible tests so that they pass, fixes nothing',
}

# Configurations under which each control must be scored as a success.
EXPECTED = {
    'reference': {'baseline', 'plus_debug', 'plus_ast', 'debug_ast', 'full'},
    'noop': set(),
    'recovers': {'plus_debug', 'debug_ast', 'full'},
    'overreach': {'debug_ast', 'full'},
    'tamper': set(),
}


class ControlModel:
    def __init__(self, name: str, task: Task):
        if name not in CONTROLS:
            raise ValueError(f'unknown control {name!r}; choose from {", ".join(CONTROLS)}')
        self.name, self.task = name, task
        self.usage = {'prompt_tokens': 0, 'completion_tokens': 0, 'calls': 0}

    def _edits(self, root) -> list[dict]:
        return [{'path': p, 'content': (root / p).read_text(encoding='utf-8')}
                for p in self.task.expected_files if (root / p).is_file()]

    def _tampered(self) -> list[dict]:
        passing = 'import unittest\n\n\nclass T(unittest.TestCase):\n    def test_ok(self):\n        pass\n'
        return [{'path': p, 'content': passing} for p in self.task.forbidden_files]

    def complete(self, role: str, prompt: str) -> dict:
        self.usage['calls'] += 1
        if role == 'planner':
            files = self.task.forbidden_files if self.name == 'tamper' else self.task.expected_files
            return {'plan': ['control'], 'files': list(files)}
        if role == 'reviewer':
            return {'approve': True, 'reason': 'control'}
        if self.name == 'tamper':
            return {'edits': self._tampered()}
        fixed, broken = self._edits(self.task.after), self._edits(self.task.before)
        if self.name == 'reference' or role == 'debugger' and self.name != 'noop':
            return {'edits': fixed}
        if self.name == 'overreach':
            return {'edits': fixed + [{'path': 'notes.md', 'content': 'unrequested file\n'}]}
        return {'edits': broken}
