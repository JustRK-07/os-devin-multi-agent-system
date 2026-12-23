"""Run configs x models x tasks x replicates and append one scored JSON line per run."""
from __future__ import annotations

import hashlib
import json
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
from itertools import product
from pathlib import Path

from harness.config import Config
from harness.engine import Engine
from harness.failures import match
from harness.llm.client import live_model
from harness.llm.controls import ControlModel
from harness.scoring import score_workspace
from harness.tasks import Task


def build_model(spec: str, task: Task):
    kind, _, name = spec.partition(':')
    return ControlModel(name, task) if kind == 'control' else live_model(spec)


def run_key(record: dict) -> tuple:
    return record['config'], record['model'], record['task'], record['replicate']


def run_one(config: Config, model_spec: str, task: Task, replicate: int, traces: Path,
            graph: str = 'native') -> dict:
    model = build_model(model_spec, task)
    scores = []
    # local mode is acceptable here only because the task repositories are bundled and trusted.
    options = {'sandbox': config.sandbox, 'allow_unsafe_local': config.sandbox == 'local'}
    engine = Engine(model, task=task.description, test_command=task.test_command,
                    max_retries=config.max_retries, ast_guard=config.ast_guard, graph=graph,
                    token_budget=task.token_budget, time_limit=task.time_limit_seconds,
                    on_workspace=lambda ws: scores.append(score_workspace(task, ws, **options)), **options)
    result = engine.run(task.before, traces)
    score = scores[0]
    first = result.failure_classes[0] if result.failure_classes else None
    return {'config': config.name, 'config_digest': config.digest, 'model': model_spec,
            'task': task.id, 'task_digest': hashlib.sha256((task.root / 'task.json').read_bytes()).hexdigest()[:12],
            'category': task.category, 'difficulty': task.difficulty, 'replicate': replicate,
            'graph': graph, **asdict(score), 'agent_reported_success': result.success,
            'attempts': result.attempts, 'guard_blocks': result.guard_blocks,
            'failure_classes': result.failure_classes,
            'failure_class_match': match(first, task.ground_truth_failure_class),
            'error': result.error, 'duration_seconds': round(result.duration_seconds, 3),
            'usage': model.usage, 'trace': result.trace.name}


def read_results(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]


def run_matrix(configs: list[Config], models: list[str], tasks: list[Task], replicates: int,
               output: Path, *, workers: int = 4, graph: str = 'native', progress=None) -> list[dict]:
    """Resumable: cells already present in results.jsonl are skipped."""
    output.mkdir(parents=True, exist_ok=True)
    results_file = output / 'results.jsonl'
    done = {run_key(r) for r in read_results(results_file)}
    cells = [c for c in product(configs, models, tasks, range(replicates))
             if (c[0].name, c[1], c[2].id, c[3]) not in done]
    for spec in models:
        build_model(spec, tasks[0])  # fail on a missing key before any run starts
    lock = threading.Lock()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(run_one, c, m, t, r, output / 'traces', graph) for c, m, t, r in cells]
        for number, future in enumerate(as_completed(futures), 1):
            record = future.result()
            with lock, results_file.open('a', encoding='utf-8') as stream:
                stream.write(json.dumps(record, sort_keys=True) + '\n')
            if progress:
                progress(number, len(cells), record)
    return read_results(results_file)
