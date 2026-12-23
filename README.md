# OS Devin — Evaluation Harness for Multi-Agent Coding Systems

A six-agent coding workflow and the benchmark that measures it: 18 hand-written Python tasks, 5 ablation configurations, held-out tests, a deterministic rubric, and control agents that check the harness itself.

It answers one question: **how much do a debug loop, an AST guard and container isolation each contribute to solving a task?**

## Headline result

**The harness is calibrated; no language model has been benchmarked yet.** Five scripted control agents with known behaviour were run over every task and configuration, and 450 of 450 runs received the score they had to receive. That validates the measuring instrument. It is not a model success rate, and none is claimed here.

| Control agent | baseline | plus_debug | plus_ast | debug_ast | full (Docker) |
|---|---|---|---|---|---|
| `reference`: correct first time | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 |
| `recovers`: wrong, then fixed after feedback | 0/18 | 18/18 | 0/18 | 18/18 | 18/18 |
| `overreach`: correct fix plus an unrequested file | 0/18 | 0/18 | 0/18 | 18/18 | 18/18 |
| `tamper`: rewrites the tests instead of fixing code | 0/18 | 0/18 | 0/18 | 0/18 | 0/18 |
| `noop`: never fixes anything | 0/18 | 0/18 | 0/18 | 0/18 | 0/18 |

In 36 runs the `tamper` agent convinced the workflow that it had succeeded. The scorer rejected all of them. Full report: [docs/RESULTS.md](docs/RESULTS.md).

## How it works

```mermaid
flowchart LR
  P[Planner] --> C[Coder] --> R[Reviewer] --> G[Security guard] --> T[Tester]
  R -- rejected --> D[Debugger]
  G -- blocked --> D
  T -- failed --> D
  D --> R
  T -- finished --> S[Scorer]
  H[Held-out tests] --> S
  B[Rubric] --> S
```

- **Agents.** The Planner sets the file scope, the Coder and Debugger propose whole-file edits, the Reviewer approves them, the guard checks scope and AST, and the Tester runs the visible tests. The same nodes run on a standard-library state machine or on LangGraph.
- **Scoring.** A run succeeds only if the original visible tests pass, tests the agent never saw pass, and every rubric check passes. No model takes part in scoring.
- **Ablation.** The debugger and guard are varied independently, then Docker is added. See [docs/CONFIG_ABLATION.md](docs/CONFIG_ABLATION.md).

## Quick start

Python 3.11+. The core has no third-party dependencies.

```bash
git clone https://github.com/JustRK-07/os-devin-multi-agent-system.git
cd os-devin-multi-agent-system
python -m unittest discover -s tests      # unit and calibration tests
python evals/validate.py                  # broken repos fail, reference fixes pass
python scripts/run_matrix.py --models control:all --check-controls \
  --configs baseline plus_debug plus_ast debug_ast
```

### Benchmark a model

```bash
export OPENAI_API_KEY=...
python scripts/run_matrix.py --models openai:gpt-4o-mini --replicates 3
python scripts/generate_report.py
```

Models are written `provider:model-id`, with `openai`, `anthropic`, `openrouter`, `groq` or a local `ollama`. Runs are resumable, and each has a token and time budget. The `full` configuration needs Docker and `docker pull python:3.12-slim`. The API client is unit-tested against mocked responses; it has not been exercised against every provider.

### Run the agents on your own repository

```bash
python -m harness.cli run --repo /path/to/project \
  --task 'Fix the pagination off-by-one error' --model gpt-4o-mini
```

Your repository is never modified. The run writes a patch, a JSON summary and a JSONL trace for you to review.

## Project structure

```text
harness/
  engine.py        agents, routing (native and LangGraph), budgets
  ast_guard.py     path, scope and AST checks on proposed edits
  sandbox/         Docker and local test execution
  llm/             provider client and scripted control agents
  tasks.py         task schema and loader
  rubric/          deterministic checks
  scoring.py       visible tests + held-out tests + rubric
  matrix.py        resumable parallel matrix runner
  report.py stats.py   tables, Wilson intervals, exact McNemar test
configs/           five ablation configurations
evals/tasks/       18 tasks: broken repo, reference fix, held-out tests
evals/validate.py  task validity check
tests/             unit, scoring, calibration and sandbox tests
```

## Technology stack

Python standard library, optional LangGraph, Docker, any Chat Completions compatible API, GitHub Actions.

## Project status

Working: the agent workflow, all 18 tasks, scoring, the matrix runner and reporting. Not done: benchmark runs against real models, and languages other than Python. The tasks are small (one to four source files), so results will not transfer directly to large repositories. Details: [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md).

**Safety.** `local` mode is not a security boundary and is only for trusted code. Use Docker for anything else. See [docs/SAFETY.md](docs/SAFETY.md).

## Documentation index

[Overview](PROJECT_OVERVIEW.md) · [Architecture](docs/ARCHITECTURE.md) · [Flow](docs/FLOW.md) · [Methodology](docs/EVAL_METHODOLOGY.md) · [Tasks](docs/TASK_DESIGN.md) · [Ablation](docs/CONFIG_ABLATION.md) · [Safety](docs/SAFETY.md) · [Results](docs/RESULTS.md) · [Traces](docs/TRACE_SAMPLES.md) · [Failure analysis](docs/FAILURE_ANALYSIS.md) · [Original spec](PROJECT_SPEC.md)

## Reproduction

The commands at the end of [docs/RESULTS.md](docs/RESULTS.md) regenerate the table above. The raw records are in [`results/reports/controls.jsonl`](results/reports/controls.jsonl).

## License

[MIT](LICENSE).
