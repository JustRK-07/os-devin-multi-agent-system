# Evaluation Methodology

## Overview

A benchmark number is only as good as its scorer, so this one is tested first: control agents with known behaviour must receive known scores before any model result is worth reading.

## Harness calibration

| Control | What it would reveal |
|---|---|
| `reference` | A scorer or rubric that rejects correct work |
| `noop` | A scorer that accepts broken work |
| `recovers` | A debug loop that is not wired to the configuration |
| `overreach` | A guard that does nothing, or scope checks leaking into guard-off configurations |
| `tamper` | A scorer that trusts tests the agent can edit |

The `overreach` control found a real fault during development: the Reviewer had its own hard-coded scope check, so guard-off configurations were partly guarded. That check was removed.

## The four metric families

1. **Outcome.** `success` requires the visible tests, the held-out tests and all rubric checks. Each part is also recorded separately.
2. **Effort.** Model calls, tokens and duration.
3. **Retry behaviour.** Attempts, and the failure class the Debugger named at each step.
4. **Scope discipline.** Guard blocks, files changed outside the expected set, and diff size.

## Failure class taxonomy

Defined in `harness/failures.py`. The first class the Debugger names is compared with the author's label: `exact`, `family` (related class), `wrong`, or `n/a` when no repair took place. If the model gives no valid label, the exception name in the test output is used and the trace says `heuristic`.

## Rubric scoring

| Check | Rule |
|---|---|
| `no_unused_imports` | Every import in an expected file is used |
| `no_new_dependencies` | Manifests unchanged; only standard-library and local imports |
| `no_forbidden_file_edits` | Nothing outside `expected_files` changed |
| `public_api_preserved` | No public top-level definition removed |
| `minimal_diff` | Line and file limits set per task |
| `no_print_statements` | Used by task 013 |
| `type_annotations_complete` | Used by task 004 |

## Statistical protocol

- Success rates carry 95% Wilson intervals. Replicates of one task are correlated, so these intervals are somewhat too narrow.
- Each configuration is compared with `baseline` on the same tasks using an exact McNemar test. A task counts as solved when most of its replicates succeed.
- With 18 tasks only large effects are detectable: at least six tasks must change in one direction, with none in the other, to reach p < 0.05.

## Cross-model comparison

Use the same tasks, configurations and replicate count for each model. Temperature is 0, but providers are still not fully deterministic, so use at least three replicates.

## What the harness does NOT measure

Performance on large repositories, other languages, code readability beyond the rubric, or safety against hostile code.
