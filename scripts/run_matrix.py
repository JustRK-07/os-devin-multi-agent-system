#!/usr/bin/env python3
"""Run the ablation matrix.

  python scripts/run_matrix.py --models control:all --check-controls
  python scripts/run_matrix.py --models openai:gpt-4o-mini --replicates 3
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from harness.config import ORDER, load_config  # noqa: E402
from harness.llm.client import ModelError  # noqa: E402
from harness.llm.controls import CONTROLS  # noqa: E402
from harness.matrix import run_matrix  # noqa: E402
from harness.report import control_mismatches, render  # noqa: E402
from harness.tasks import load_tasks  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--models', nargs='+', required=True, help='provider:model-id, control:<name> or control:all')
    parser.add_argument('--configs', nargs='+', default=list(ORDER), choices=ORDER)
    parser.add_argument('--tasks', nargs='*', help='task ids or numeric prefixes (default: all)')
    parser.add_argument('--replicates', type=int, default=1)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--graph', choices=['native', 'langgraph'], default='native')
    parser.add_argument('--output', type=Path, default=Path('results/raw'))
    parser.add_argument('--check-controls', action='store_true', help='exit 1 if any control is mis-scored')
    args = parser.parse_args()
    models = [m for spec in args.models
              for m in ([f'control:{c}' for c in CONTROLS] if spec == 'control:all' else [spec])]

    def progress(number, total, record):
        print(f'[{number}/{total}] {"PASS" if record["success"] else "fail"} '
              f'{record["config"]} {record["model"]} {record["task"]}', flush=True)

    try:
        records = run_matrix([load_config(c) for c in args.configs], models, load_tasks(only=args.tasks),
                             args.replicates, args.output, workers=args.workers, graph=args.graph, progress=progress)
    except (ModelError, ValueError) as exc:
        print('ERROR:', exc, file=sys.stderr)
        return 2
    print('\n' + render(records))
    return int(args.check_controls and bool(control_mismatches(records)))


if __name__ == '__main__':
    sys.exit(main())
