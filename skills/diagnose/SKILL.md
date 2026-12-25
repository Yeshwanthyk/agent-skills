---
name: diagnose
description: Diagnose a reproducible failure, a live runtime symptom, or a supplied trace or profile; fix and verify the cause when requested.
---

# Diagnose

Get a red signal, find the first divergence, fix it there and show the same signal green.

## Reproduce

- A supplied trace, profile or dump replaces a live reproduction: follow [trace forensics](references/trace-forensics.md).
- A live runtime symptom to explain without a fix: follow [runtime forensics](references/runtime-forensics.md).
- Otherwise drive the affected surface yourself and capture a red signal you can rerun. If you can't reach the surface, name the limit and the strongest substitute; do not call it a reproduction.

## Find the divergence

Compare expected and actual values at each boundary until you find the first one that differs. Use probes that separate competing explanations, then remove them. One mechanism must explain how the symptom occurs; a plausible story without a confirming probe is inconclusive.

- On restart failures, suspect stale state before code: config, caches, locks and serialized data change between runs.
- After two fixes on one assumption fail the same check, stop patching. Find which actors actually hold the state or effect, test the assumption and revise the model.
- Check sibling callers when the mechanism is shared.

## Correct

A diagnosis-only request ends with the cause and evidence. When a fix is requested, change the first divergence, not the symptom. A workaround that needs a paragraph to justify it is a symptom fix.

When a cheap local test can pin the red signal, write it first and see it fail for the intended reason. Prefer no new test over one that asserts mocks, internals or timing; use a script or browser drive instead. Never weaken a test to match a wrong implementation. Use [architect](../architect/SKILL.md) when the target shape is unsettled.

## Report

Rerun the original red signal on the same surface, plus retry, restart or sibling checks when they are part of the mechanism. If you can't, the fix is unproven; say so.

Lead with the root cause: red signal, first divergence, causal chain, fix, before and after evidence, and what remains uncertain. When the deciding fact took a deep dig, propose the cheap, always-on signal that would have shown it.
