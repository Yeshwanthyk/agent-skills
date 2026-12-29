# Prove it works

**Read when:** choosing proof, claiming done, or judging evidence, a number or a prior summary.

- Check at the boundary the claim names. A fake backend, a self-test or a headless page load does not prove a live-stack or on-screen claim. Label each claim ran, read or proxy.
- For a defect, show a red signal anyone can rerun against the real code, then the same path green. A model-only counterexample is a lead until it replays on the code.
- A test asserts behavior through the public boundary, with an expected result that does not come from the implementation. It must fail when the behavior breaks.
- When a check fails unexpectedly, suspect the observation method before the system.
- Give a count with the command and path that produced it. When it differs from the last report, say why.
- For a measured number, ask "why not double?" and name the limiter from evidence taken during a run. Vet performance numbers with the [benchmark checklist](../../hillclimb/references/benchmark-checklist.md).
- Summaries, transcripts and worker reports are leads. Check them against the live repo, diff and runtime. A changed patch invalidates evidence that depended on its old behavior.
- In a sweep, migration or stack, check each unit before starting the next. Rerun a unit only for changed inputs, incompatible output or an observed defect; a missing progress marker is not a reason.
- Stop adding checks once the evidence covers the claim.
