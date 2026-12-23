# Safety

## Overview

The harness runs code written by a language model. Use Docker for any code you do not trust.

## The safety baseline

Always on, in every configuration:

- Work happens in a temporary copy; the input repository is not modified.
- Edits cannot use absolute, hidden, traversal or symlinked paths.
- Test commands must start with `python` or `pytest` and may not contain shell syntax.
- Code under test receives an allow-list of environment variables, so it does not inherit API keys.
- Every test run has a time limit, and timed-out processes and containers are removed.

## Experimental isolation levels

| | local | docker |
|---|---|---|
| Network | **available** | none |
| Filesystem | **the user's own permissions** | read-only, small temporary directory |
| User | current user | unprivileged, no capabilities |
| Limits | CPU time, memory, wall clock | CPU, memory, processes, wall clock |

**`local` is not a security boundary.** The harness requires an explicit opt-in for it. The matrix runner uses it with the bundled tasks, but a live model writes the code that runs, so on a machine you care about run live models with `--configs full` or inside a disposable VM.

## Why safety is not an experimental variable

Path safety stays on in `baseline` so that no configuration can write outside its workspace. Only scope and AST rules are switched.

## What the harness does NOT protect against

Container escapes, hostile Docker images, or prompt injection that produces plausible but wrong code. The AST guard is a filter and can be bypassed.

## Threat model

A model that is careless or over-eager, not a determined attacker.

## Audit

Every agent decision, rejection and test result is written to a JSONL trace. Prompts and keys are not.

## Future safety work

A gVisor or microVM sandbox, and running live models in Docker by default in every configuration.
