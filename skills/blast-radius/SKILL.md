---
name: blast-radius
description: Investigate what a change could break beyond its diff and prove the important safety claims.
disable-model-invocation: true
---

# Blast radius

Find the breakage a diff or grep can miss, then prove the one or two facts the safety conclusion depends on.

## Investigate

1. Read the diff and the changed or deleted symbols. Note behavior hidden in types, serialization, timing, flags and generated output.
2. Name the few facts that make the change safe or unsafe. Look past direct callers: dependency versions, lifecycle order, wire and storage formats, other languages, feature flags and multi-hop consumers.
3. For stateful changes, trace changed writes and guards, exits that skip cleanup, and work no longer awaited. Give each finding a starting state, ordered events with code references, a consequence and the smallest confirming check. When event order decides safety, use [invariants](../invariants/SKILL.md).

Tie every risk to a concrete path or symbol.

## Prove

Take each safety fact as far down this ladder as is cheap, and say where it stopped. Facts that stop before 4 are unproven.

1. Asserted. Worthless on its own.
2. Cited: a real `file:line`, or the dependency's own source.
3. Reasoned: the failure walked step by step, and it does not reach.
4. Executed: a small script or test that imports the version the app ships, calls the exact function and fails loudly if the fact is wrong.
5. Reproduced in the running app.

## Report

- **What changed**, including non-obvious behavior.
- **Safety facts**, each with its rung and proof.
- **Risks** with a concrete break path: likelihood, impact, location and check.
- **Cleared and unproven**, so limits are visible.
- **Before merge**, the cheapest check that would catch the material bug.
