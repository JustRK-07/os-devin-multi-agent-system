# Project Overview — OS Devin

## Project status

The agent workflow and the evaluation harness both work. The harness has been calibrated with scripted controls. No language model has been benchmarked.

## What is implemented today

| Area | State |
|---|---|
| Six-role workflow, native and LangGraph | Working; a test asserts both give the same outcome |
| 18 tasks with reference fixes and held-out tests | Checked by `evals/validate.py` |
| Rubric, scorer, failure classification | Working, unit-tested |
| Five configurations and a resumable matrix runner | Working |
| Wilson intervals, exact McNemar test, report | Working |
| Docker isolation | Exercised by all 90 `full` control runs |
| Live model client | Unit-tested with mocked responses only |

## What is not implemented yet

- Benchmark results for any language model
- Languages other than Python
- Repository-wide dependency analysis: the guard checks one file at a time
- Automatic pull requests or a dashboard

## Documentation completeness

`python scripts/check_docs.py` checks that every document exists, has its required sections, and has working links. [PROJECT_SPEC.md](PROJECT_SPEC.md) is the original design target, not a description of the code.

## Verification

```bash
python -m unittest discover -s tests
python evals/validate.py
python scripts/run_matrix.py --models control:all --check-controls
python scripts/check_docs.py
```

## Roadmap

1. Run at least two models with three replicates and publish the results, whatever they are.
2. Add larger tasks taken from real repositories.
3. Extend the guard to cross-file callers.
