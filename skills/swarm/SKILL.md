---
name: swarm
description: Run a bounded parallel investigation or solution race, or compare candidates best-of-N and synthesize one verified result.
disable-model-invocation: true
---

# Swarm

Split work across independent workers and return one verified result. Dispatch through the [delegation contract](../yesh-router/references/delegation.md).

## Frame

State the done condition and the final artifact, then choose a shape:

- **Partition:** non-overlapping slices, each covered.
- **Race:** the same brief and raw inputs to several workers. Declare `first-pass`, `rank-all` or [`best-of`](#best-of) before launch. Use it for a requested bakeoff or a consequential choice; a settled mechanical task needs one implementation.
- **Program:** dependent units with shared integration.

Each worker must add distinct evidence or judgment. Each mutable path has one writer. When writers work in parallel, read [worktrees](../yesh-router/references/worktrees.md) before the first dispatch.

Ask each worker for `PASS`, `ISSUES` or `BLOCKED` with evidence. Launch independent workers together. Check consequential claims against the repo or runtime, resolve overlaps, and report dropouts and blocked slices.

## Program

Order units by real dependencies, riskiest unknown first. Give a dependent unit the actual completed artifact. Try an unfamiliar workflow on one unit before scaling it. Integrate under one owner and run the integrated checks; the reviewer is not the author.

Keep a short checkpoint of units, owners, evidence and pending decisions when work could outlive the session. A user hold stops new changes and goes to every worker. PRs and publication need a user request.

## Best-of

Define the artifact and observable selection criteria before launch.

1. **Complete.** Each candidate delivers a whole artifact in its own write target. Keep failed candidates visible.
2. **Cross-judge.** A separate read-only reviewer scores every candidate against the criteria. Prefer a different model family; otherwise state the limit.
3. **Choose a base.** Read every candidate and score each criterion before comparing with the judge. Pick the one a maintainer can extend without breaking invariants; between near-ties, take the smaller API.
4. **Graft** one or two parts per losing candidate, by hand, so the result keeps one design. Candidates that converge need no grafts. Candidates that diverge wildly mean the frame was vague: reframe and rerun rather than averaging.
5. **Verify the combined result.** A candidate passing does not show that the combination works.

Deliver the artifact, why it won, the grafts and the verification. If only one candidate finished, say it beat nothing.

## Completion

Every slice has a result or a named gap, every worker is accounted for, and the final result is verified where it runs.
