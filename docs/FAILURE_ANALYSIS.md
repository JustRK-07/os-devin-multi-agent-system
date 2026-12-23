# Failure Analysis

No language model has been benchmarked, so there are no model failures to analyse yet.

Calibration produced two findings about the harness itself:

1. **Agent-reported success is not evidence.** In 36 of 90 `tamper` runs the workflow reported success after the agent rewrote the visible tests. This happens whenever the Planner puts the test file in scope and the guard is off. Grading against pristine tests rejected all 36.
2. **A hidden scope check confounded the ablation.** The Reviewer rejected edits that exceeded the plan even when the guard was switched off. The `overreach` control exposed it in 18 runs, and it was removed.

For your own runs, [the report](RESULTS.md) lists rubric failures and runs that passed the visible tests but failed the held-out ones.
