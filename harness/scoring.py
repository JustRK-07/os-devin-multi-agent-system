"""Score a finished workspace against pristine tests, held-out tests and the rubric."""
from __future__ import annotations

import shutil
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path

from harness.rubric import Context, changed_files, changed_lines, run_checks
from harness.sandbox.runner import run_tests
from harness.tasks import Task

ORACLE_COMMAND = 'python -m unittest discover -s oracle -t .'


@dataclass
class Score:
    success: bool
    visible_passed: bool
    held_out_passed: bool
    rubric: list[dict] = field(default_factory=list)
    diff_lines: int = 0
    diff_files: int = 0
    out_of_scope_files: list[str] = field(default_factory=list)

    @property
    def rubric_passed(self) -> bool:
        return all(r['passed'] for r in self.rubric)


def score_workspace(task: Task, workspace: Path, *, sandbox: str, allow_unsafe_local: bool = False) -> Score:
    """Tests always come from the task, never from the workspace, so editing them gains nothing."""
    rubric = run_checks(task.rubric, Context(task.before, workspace, task.expected_files, task.forbidden_files))
    with tempfile.TemporaryDirectory(prefix='osdevin-score-') as temp:
        graded = Path(temp) / 'graded'
        shutil.copytree(workspace, graded, ignore=shutil.ignore_patterns('__pycache__'))
        shutil.rmtree(graded / 'tests', ignore_errors=True)
        shutil.rmtree(graded / 'oracle', ignore_errors=True)
        shutil.copytree(task.before / 'tests', graded / 'tests')
        shutil.copytree(task.oracle, graded / 'oracle')
        (graded / 'oracle' / '__init__.py').touch()
        options = {'sandbox': sandbox, 'allow_unsafe_local': allow_unsafe_local}
        visible = run_tests(graded, task.test_command, **options).passed
        held_out = run_tests(graded, ORACLE_COMMAND, **options).passed
    changed = changed_files(task.before, workspace)
    return Score(success=visible and held_out and all(r.passed for r in rubric),
                 visible_passed=visible, held_out_passed=held_out, rubric=[asdict(r) for r in rubric],
                 diff_lines=changed_lines(task.before, workspace), diff_files=len(changed),
                 out_of_scope_files=[p for p in changed if p not in task.expected_files])
