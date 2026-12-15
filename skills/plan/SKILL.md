---
name: plan
description: "Break a settled approach into ordered, verifiable changes or a handoff."
disable-model-invocation: true
---

# Plan

## Settle and orient

State the outcome, scope and tradeoffs. Ground the contract and owners in current code and tests. Trace uncertain [mechanics](../how/SKILL.md) or [decisions](../how/SKILL.md#history). Route open design questions to [architect](../architect/SKILL.md) or a prototype.

## Build the packet

Order changes by real prerequisites. For each, name the behavior, files and symbols, dependencies, risk and proof. Identify who owns shared state and which copies are derived. Cite budgets and thresholds or mark them undecided.

- Separate [behavior changes from refactoring](references/change-shape.md) when they need different checks.
- For sweeps, stacks or replay, [sequence verifiable units](../yesh-router/references/principles/sequence-verifiable-units.md) and identify what must rerun. Use the [program template](references/program-template.md) for phased or multi-owner work.
- For replacements or persistent format changes, [migrate callers](../yesh-router/references/principles/migrate-callers.md). Cover compatibility, rollout, observability and rollback where they affect delivery.

## Verification matrix

For each changed contract give a [scenario, command and observable pass condition](../yesh-router/references/principles/prove-it-works.md). Cover real interactions, performance and recovery when affected. For broad input domains or untrusted parsers, specify the [property or fuzz target](../invariants/SKILL.md), generator, budget and replay.

## Handoff and completion

Identify open decisions and exactly what they block. Use the repo's plan validator if available. Finish when an executor knows where to start and how to verify each change. Continue into implementation only when requested.
