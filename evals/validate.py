#!/usr/bin/env python3
"""Check every task: the broken repo must fail, the reference fix must score as a success."""
from __future__ import annotations

import argparse
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from harness.sandbox.runner import run_tests  # noqa: E402
from harness.scoring import score_workspace  # noqa: E402
from harness.tasks import Task, load_tasks  # noqa: E402


def validate(task: Task) -> list[str]:
    problems = []
    local = {'sandbox': 'local', 'allow_unsafe_local': True}
    if run_tests(task.before, task.test_command, **local).passed:
        problems.append('visible tests pass on the broken repo')
    if score_workspace(task, task.before, **local).success:
        problems.append('the broken repo scores as a success')
    score = score_workspace(task, task.after, **local)
    if not score.visible_passed:
        problems.append('visible tests fail on the reference fix')
    if not score.held_out_passed:
        problems.append('held-out tests fail on the reference fix')
    problems += [f'rubric {r["name"]} fails on the reference fix: {r["detail"]}'
                 for r in score.rubric if not r['passed']]
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tasks', nargs='*', help='task ids or numeric prefixes (default: all)')
    tasks = load_tasks(only=parser.parse_args().tasks)
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(validate, tasks))
    for task, problems in zip(tasks, results):
        print(f'{"FAIL" if problems else "ok  "} {task.id}' + ''.join(f'\n       {p}' for p in problems))
    failed = sum(map(bool, results))
    print(f'{len(tasks) - failed}/{len(tasks)} tasks valid')
    return int(failed > 0)


if __name__ == '__main__':
    sys.exit(main())
