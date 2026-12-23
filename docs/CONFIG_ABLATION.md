# Configuration Ablation

## Overview

The debugger and the AST guard form a 2×2 design, so each can be measured alone and together. Docker is then added on top.

## The configurations

| | guard off | guard on |
|---|---|---|
| **debugger off** | `baseline` | `plus_ast` |
| **debugger on** | `plus_debug` | `debug_ast` |

`full` is `debug_ast` running in Docker. Each configuration is a TOML file in [`configs/`](../configs).

## Reading the ablation table

| Compare | To measure |
|---|---|
| `baseline` → `plus_debug` | The debug loop alone |
| `baseline` → `plus_ast` | The guard alone |
| `plus_debug` → `debug_ast` | The guard when a rejection can be repaired |
| `debug_ast` → `full` | Docker isolation |

The original design had no `debug_ast`, so `full` changed two things at once and Docker's effect could not be separated.

A guard without a debugger can only turn a run into a failure, because nothing acts on the rejection. Its value should appear in `debug_ast`.

## Component-by-component reference

- **Debugger.** Up to two repair attempts using the error and test output.
- **AST guard.** Rejects edits outside the planned files, removed definitions, dangerous calls and embedded credentials. With the guard off, only path safety applies.
- **Docker.** No network, read-only root, no capabilities, unprivileged user, and limits on memory, CPU and processes.

## What the ablation does NOT isolate

The Planner, Coder and Reviewer are always on, so their individual contributions are not measured.

## Adding a new configuration

Add `configs/<name>.toml`, add the name to `ORDER` in `harness/config.py`, and state in `EXPECTED` in `harness/llm/controls.py` which controls must succeed under it.
