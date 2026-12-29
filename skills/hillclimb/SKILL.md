---
name: hillclimb
description: "Make something measurably faster or better: baseline, change one thing, measure, keep or revert."
disable-model-invocation: true
---

# Hillclimb

Use to make something measurably better: a one-off slowdown, or a sustained climb toward a target. One change, one measurement, keep or revert. Reading source is not measuring.

## Every performance task

1. **Baseline** the workload that reproduces the complaint. Name the metric, data size and concurrency. Vet this and every later number with the [benchmark checklist](references/benchmark-checklist.md). If you can't measure, say so and claim no speedup.
2. **Find the dominant cost and its limiter** from a profile, then try fixes cheapest first: don't do it; don't do it again; do it less; do it later; do it when they're not looking; do it concurrently; do it cheaper. A new cache needs an invalidation rule and new concurrency needs one owner per write target.
3. **Change one thing,** then measure again under the same conditions, alternating sides. Keep it only when the metric moves past noise and behavior checks stay green. Revert the rest in full.

For a one-off slowdown, stop when the complaint is resolved. Report the verdict, baseline, final, run count, range, limiter and artifact paths.

## Climbing toward a target

- **Stop predicate.** Pair the target with a floor on attempts, so a lucky early win can't end the run: "at least 50% better than baseline and at least 10 iterations". Use the user's numbers; ask when a consequential target is missing. Never relax it.
- **Frozen harness.** One command prints the median of N runs, the error count and the work done. Before freezing it, show that the slow case and an easy case separate. Record the baseline and a green regression gate before any change.
- **Log.** Append one row per attempt to `.audit/<task>.tsv` (`ts`, `phase`, `decision`, `why`, `evidence`, `result`) and read it before the next. The hypothesis is `why`, the change is `decision`, before and after plus the gate is `evidence`, kept or reverted is `result`. Correct a row by adding another. Keep the file out of git unless asked. When commits are authorized, make one per accepted change.
- **Plateau.** After several rejects, change category, combine near-misses or try something more radical. Correctness and simplicity outrank the number.
- **Parallel hypotheses** each get their own git worktree, but measure one at a time on the same machine.
- **Close.** Check every row of the log against the runs. Report baseline to final with percent change, kept and reverted counts, each accepted change on one line, the regression result, the harness command, the log path and the best untried idea.
