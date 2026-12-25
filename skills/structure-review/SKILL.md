---
name: structure-review
description: Review code structure for concrete ownership, contract, and maintainability problems.
disable-model-invocation: true
---

# Structure review

Judge whether the structure supports the intended behavior without unnecessary coordination. A review produces findings; correct them only when asked. To restructure a whole area, use [untangle](../untangle/SKILL.md).

Trace enough of the production path and its checks to understand the affected boundary. Use the principle that fits a real choice in the change: [simplicity](../yesh-router/references/principles/simplicity.md), [boundary discipline](../yesh-router/references/principles/boundary-discipline.md), [state ownership](../yesh-router/references/principles/state-ownership.md) or [prove it works](../yesh-router/references/principles/prove-it-works.md). When behavior spans nested callbacks, observers, handlers or continuations, assess the [callback family](callback-families.md) together before judging its functions.

## Report

Give **correctness** and **maintainability** separate verdicts, each with findings or "no findings in the inspected scope" and its limits. Passing tests support the exercised behavior, not the design.

Order findings by consequence. Each needs a code location, a concrete failure or a change scenario that costs coordination, the smallest useful correction and a check that would establish it. Separate observed problems from plausible risks, and name when to revisit a deferred one.

For tool evidence, record the command, scope, skipped detectors and blind spots. Give each warning a disposition: finding, justified retention or unresolved. Low per-function complexity can hide one family's burden across nested functions, and an empty state report is not an ownership proof.

Keep boundaries that serve a real contract. No findings is a valid result.

**Slop gate.** When the agent-inbox vault (`$AGENT_INBOX`, default `~/agent-inbox`) has `repos/<repo>/slop-gate.md` for this repository, run `harrow audit . --base <base>`, then follow that file's steps: it checks the diff against its own entries and the **Code** section of the vault's `mistakes.md`.

For a deeper design dispute or source attribution, consult [references.md](references.md).
