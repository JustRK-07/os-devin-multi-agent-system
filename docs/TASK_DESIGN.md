# Task Design

## Overview

18 hand-written Python tasks. Each has a broken repository, a reference fix, visible tests and held-out tests. They are deliberately small: one to four source files using only the standard library.

## Task schema

```text
evals/tasks/002_fix_off_by_one_in_pagination/
  task.json       description, expected files, limits, rubric, failure class
  repo_before/    what the agent receives, including visible tests
  repo_after/     reference fix, never shown to the agent
  oracle/         held-out tests, never shown to the agent
```

`harness/tasks.py` validates every field when loading.

## Oracle

The visible tests describe the problem. The held-out tests check that it was solved in general, for example by comparing against a brute-force implementation or trying every page size. Code written only to satisfy the visible tests fails here.

## Rubric

Each task lists its checks and diff limits in `task.json`. See [the methodology](EVAL_METHODOLOGY.md#rubric-scoring).

## Difficulty mix

6 easy, 7 medium, 5 hard.

## Category mix

8 bug fixes, 4 features, 4 refactors, 2 dependency upgrades.

## Ground truth failure class

The author's label for the root cause. Refactors with no runtime fault use `other`.

## Task authoring workflow

1. Write the fixed code, then introduce the fault.
2. Write visible tests that fail on the broken version.
3. Write held-out tests that cover the general behaviour.
4. State every requirement the held-out tests rely on in the description.
5. Run `python evals/validate.py --tasks <id>`.

## Immutability

Do not edit a task after publishing results for it. Results store a digest of `task.json` so a later change can be noticed.

## Example tasks

| Task | Difficulty | Category |
|---|---|---|
| 001 Remove dead imports | easy | refactor |
| 002 Off-by-one in pagination | medium | bug fix |
| 003 Mutable default argument | easy | bug fix |
| 004 Type hints for a public API | medium | refactor |
| 005 Recursive binary search | hard | bug fix |
| 006 Percent formatting to f-strings | easy | refactor |
| 007 Duration parser validation | medium | feature |
| 008 Nested configuration merge | medium | bug fix |
| 009 Migrate off `datetime.utcnow` | easy | upgrade |
| 010 LRU cache eviction | hard | bug fix |
| 011 Async and await misuse | hard | bug fix |
| 012 Retry with backoff | medium | feature |
| 013 Debug prints on stdout | easy | bug fix |
| 014 CSV quoting | easy | bug fix |
| 015 Extract a shared helper | hard | refactor |
| 016 Dependency cycle detection | hard | feature |
| 017 Migrate to `collections.abc` | medium | upgrade |
| 018 Free calendar slots | medium | feature |
