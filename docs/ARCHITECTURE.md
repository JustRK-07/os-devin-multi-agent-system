# Architecture

## Overview

Two layers: an agent workflow (the subject) and an evaluation harness (the instrument). The harness never trusts anything the workflow reports about itself.

## Component diagram

```mermaid
flowchart TB
  subgraph harness
    M[matrix.py] --> E[engine.py]
    M --> SC[scoring.py]
    CF[config.py] --> M
    TK[tasks.py] --> M
    SC --> RB[rubric/]
    M --> RP[report.py]
  end
  E --> L[llm/client.py or llm/controls.py]
  E --> AG[ast_guard.py]
  E --> SB[sandbox/runner.py]
  SC --> SB
```

## Data flow

1. The matrix runner builds one `Engine` per (config, model, task, replicate).
2. The engine copies `repo_before` to a temporary workspace and runs the agents there.
3. Before the workspace is deleted, the scorer grades it.
4. One JSON line per run is appended to `results.jsonl`.
5. The report is a pure function of those lines.

## Module breakdown

| Module | Responsibility |
|---|---|
| `engine.py` | Agents, routing, retry limit, token and time budgets, patch export |
| `ast_guard.py` | Path safety, file scope, removed definitions, dangerous calls, credentials |
| `sandbox/runner.py` | Run a test command in Docker or a local process |
| `llm/client.py` | Chat Completions client with retry and token accounting |
| `llm/controls.py` | Scripted agents with known correct scores |
| `tasks.py`, `config.py` | Validated loading of tasks and configurations |
| `rubric/`, `scoring.py` | Deterministic grading |
| `failures.py` | Failure classes, families, output classifier |
| `matrix.py`, `report.py`, `stats.py` | Execution, tables, statistics |

## Data model

`Task` and `Config` are frozen dataclasses. `WorkflowState` is the dictionary passed between agents. `Score` holds the verdict. Each result line also records digests of the configuration and task files, so a changed definition is visible.

## External dependencies

None for the core. LangGraph is optional. Docker is needed for the `full` configuration.

## Design invariants

- Reference fixes and held-out tests never enter a workspace or a prompt.
- Tests used for grading come from the task directory, never from the workspace.
- The input repository is never modified.
- Path safety is always on, whatever the configuration.
- No model takes part in scoring.
