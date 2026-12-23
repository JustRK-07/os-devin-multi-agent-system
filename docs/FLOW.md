# Flow

## Overview

One run is one (config, model, task, replicate) cell.

## Phase 1: Setup

Load and validate the task and configuration, build the model client, and copy `repo_before` to a temporary workspace. Missing API keys fail before any run starts.

## Phase 2: Pipeline

Planner → Coder → Reviewer → Security → Tester. A rejection, a block or a failing test goes to the Debugger while retries remain, and its new edits return to the Reviewer. The Debugger receives the error and the test output and must name a failure class.

## Phase 3: Scoring

The workspace is copied, its `tests/` directory is replaced with the original, and the held-out tests are added. Both suites run in the same sandbox as the agent, then the rubric is applied to the diff.

## Phase 4: Teardown

The workspace is deleted. The patch, summary, trace and scored line remain.

## Error paths

| Event | Outcome |
|---|---|
| Provider error | Retried with backoff for 408, 429 and 5xx; otherwise the run fails and is scored |
| Token or time budget used up | The next model call is refused and the current workspace is scored |
| Test timeout | Process group killed, container removed, classified as `timeout` |
| Invalid source | Rubric checks fail; the run is a failure, not a crash |

## Per-config flow differences

| | Debugger | AST guard | Sandbox |
|---|---|---|---|
| baseline | off | path safety only | local |
| plus_debug | 2 retries | path safety only | local |
| plus_ast | off | on | local |
| debug_ast | 2 retries | on | local |
| full | 2 retries | on | Docker |

## Matrix flow

Cells run in a thread pool. Finished cells are skipped on restart, so an interrupted matrix can be resumed with the same command.
