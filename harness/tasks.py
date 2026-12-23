"""Benchmark task loading and schema validation."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from harness.failures import FAILURE_CLASSES
from harness.rubric import CHECKS

TASKS_ROOT = Path(__file__).resolve().parent.parent / 'evals' / 'tasks'
CATEGORIES = {'bug_fix', 'feature_add', 'refactor', 'dep_upgrade'}
DIFFICULTIES = {'easy', 'medium', 'hard'}


@dataclass(frozen=True)
class Task:
    id: str
    title: str
    description: str
    category: str
    difficulty: str
    expected_files: tuple[str, ...]
    forbidden_files: tuple[str, ...]
    ground_truth_failure_class: str
    test_command: str
    rubric: tuple[dict, ...]
    time_limit_seconds: int
    token_budget: int
    root: Path

    @property
    def before(self) -> Path:
        return self.root / 'repo_before'

    @property
    def after(self) -> Path:
        """Reference solution. Never shown to a model."""
        return self.root / 'repo_after'

    @property
    def oracle(self) -> Path:
        """Held-out tests. Never shown to a model."""
        return self.root / 'oracle'


def load_task(root: Path) -> Task:
    root = Path(root).resolve()
    data = json.loads((root / 'task.json').read_text(encoding='utf-8'))
    try:
        task = Task(id=data['id'], title=data['title'], description=data['description'],
                    category=data['category'], difficulty=data['difficulty'],
                    expected_files=tuple(data['expected_files']),
                    forbidden_files=tuple(data['forbidden_files']),
                    ground_truth_failure_class=data['ground_truth_failure_class'],
                    test_command=data['test_command'], rubric=tuple(data['rubric']),
                    time_limit_seconds=int(data['time_limit_seconds']),
                    token_budget=int(data['token_budget']), root=root)
    except KeyError as exc:
        raise ValueError(f'{root.name}: missing field {exc}') from exc
    problems = []
    if task.id != root.name or not re.fullmatch(r'\d{3}_[a-z0-9_]+', task.id):
        problems.append('id must match the directory name and NNN_slug')
    if task.category not in CATEGORIES:
        problems.append('unknown category')
    if task.difficulty not in DIFFICULTIES:
        problems.append('unknown difficulty')
    if task.ground_truth_failure_class not in FAILURE_CLASSES:
        problems.append('unknown failure class')
    if not task.expected_files or set(task.expected_files) & set(task.forbidden_files):
        problems.append('expected_files must be non-empty and disjoint from forbidden_files')
    problems += [f'unknown rubric check {c.get("name")}' for c in task.rubric if c.get('name') not in CHECKS]
    problems += [f'missing {p.name}/' for p in (task.before, task.after, task.oracle) if not p.is_dir()]
    if problems:
        raise ValueError(f'{root.name}: ' + '; '.join(problems))
    return task


def load_tasks(root: Path = TASKS_ROOT, only: list[str] | None = None) -> list[Task]:
    """Load numbered tasks. A name in only may be a full id or its numeric prefix."""
    found = [load_task(p) for p in sorted(root.glob('[0-9][0-9][0-9]_*')) if p.is_dir()]
    if not only:
        return found
    picked = [t for t in found if t.id in only or t.id[:3] in only]
    unknown = [o for o in only if not any(o in (t.id, t.id[:3]) for t in found)]
    if unknown:
        raise ValueError(f'unknown tasks: {unknown}')
    return picked
