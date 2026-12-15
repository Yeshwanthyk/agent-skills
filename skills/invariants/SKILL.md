---
name: invariants
description: "Model races and recovery with TLA+ (EveryState) or Spock, prove properties, generate contract tests, or fuzz untrusted inputs."
---

# Invariants

## Branches

| Request | Start here |
| --- | --- |
| Model state, a race, a retry or recovery | **Model** (1). Stop with the transition model and proof strategy. |
| Check a spec or prove a guarantee | **Model** (1) and [formal modeling](references/formal-modeling.md). Use the project's spec language. |
| Test a contract across values or operation sequences | **Property** (2–5). Generate examples against the real entry point. |
| Exercise an untrusted parser, codec or protocol | **Fuzz** (2–5). Drive the boundary with coverage feedback. |

A review ends with findings. A test design ends at step 2. Build and run harnesses only when requested, reusing the project's tools and corpus. Product fixes, CI changes and scheduled campaigns need their own scope.

## Steps

### 1. Model

1. Identify the authoritative state. Record the owner and lifetime of each value, including projections, history and runtime handles. Cite the writes or guards behind implicit modes and invalid combinations. For caches, multiple writers or cleanup, read [state ownership](../yesh-router/references/principles/state-ownership.md).
2. For a visible flow, draw the intended experience from the contract before modeling the code. Save a [viz](../viz/SKILL.md) statechart (`view: states`) as `chart.viz`. Name one path per story in the user's words, from first action to visible outcome. The checker marks this same chart.
3. Build a transition table with event and payload, actor, source mode, guard, next state, write and publication. Capture command intent and read freshness. For retries, restarts or external effects, map [recovery and idempotency](../yesh-router/references/principles/recovery-and-idempotency.md). For replay from a saved cursor, check [which stages must rerun](../yesh-router/references/principles/sequence-verifiable-units.md).
4. Place each invariant at the boundary that enforces it. For implementation, [model the domain](../yesh-router/references/principles/model-the-domain.md) and check [types and constructors](../yesh-router/references/principles/type-system-discipline.md) when changing representations.
5. Trace every story and relevant race, retry, stale read, replay and recovery. Flag paths missing from the chart. Give each transition a [proof strategy](../yesh-router/references/principles/prove-it-works.md) or name the unresolved question. For reachability, ambiguous ordering or exhaustive guarantees, follow [formal modeling](references/formal-modeling.md). For a reusable project verifier, use [formal-verification-skill](../formal-verification-skill/SKILL.md).

### 2. Claim and oracle

Choose a runner from the matching reference only: [Go](references/go.md), [Python](references/python.md), [Rust](references/rust.md) or [TypeScript and Effect](references/typescript.md). Reuse the project's runner unless a required capability is missing.

For each claim that gets generated evidence, record in the existing plan or test description:

- **Invariant**: the one statement that must hold.
- **Entry point**: the real implementation boundary, not a copy or a mock of it.
- **Domain**: the generated values, operations, or input format, including invalid inputs where rejection is part of the contract.
- **Oracle**: the expected result, taken from the contract or an independent model. When a formal model exists, take the invariants and the operation alphabet from it. Derive it without the implementation's logic. A round-trip alone can share a bug in both directions; add an independent expectation where that risk matters.
- **Controls**: clock, scheduler, external services, failure injection.
- **Detectors** (Fuzz): crashes, unexpected exceptions, sanitizer findings, timeouts, invariant violations.

Generated sequential operations establish sequence behavior only. A race claim needs controlled interleavings or other concurrency evidence.

**Done** when the oracle distinguishes a product failure from a generator or harness error. For design only, name the runner, generator and budget, then stop.

### 3. Build

Check installed versions, toolchain and CLI help. Report setup failures separately. For assertions read [test-behavior](../yesh-router/references/principles/test-behavior.md). For parsing or rejection read [boundary-discipline](../yesh-router/references/principles/boundary-discipline.md).

**Property:**

- Generate boundary values, valid combinations, and explicit invalid cases where rejection is the contract.
- Build constraints into constructive generators rather than broad filters. Check that meaningful cases reach the target instead of being skipped or rejected by setup.
- For stateful contracts, generate operations against the real system and check invariants after meaningful transitions. Reset state for each example.
- Verify the generator as its own property: every value lies in the domain, every shrink candidate stays in it and is strictly smaller, and values vary across the dimensions the claim depends on.

**Fuzz:**

- Feed generated data into production code. Catch only documented rejection errors; let every unexpected failure escape.
- Reset mutable state between cases, control nondeterministic dependencies, and use disposable local resources. Keep live services and credentials out unless a scoped integration campaign requires them.
- Seed with small valid and invalid inputs. For deep structured formats, use a structure-aware generator or mutator so cases get past the first parse.
- Confirm through coverage feedback or a focused probe that instrumentation reaches the intended production code.

**Done** when a reached-target check or coverage shows the harness exercises the claimed boundary, and, for Property, the generator check passes.

### 4. Run bounded

Set an explicit budget: example count for Property; time, input-size, memory, and timeout limits for Fuzz. Start with the smallest relevant command or a short smoke run, and expand only when the task and findings justify it. For a new harness, show it catches a known regression or a temporary defect in an isolated copy when practical; otherwise report its sensitivity as unverified. Record target, command, tool version, corpus, budget, and instrumentation limits.

When a run that was asked to find bugs comes back clean, change the test before adding budget: aim the generator at one uncovered region or unproduced shape at a time, measuring coverage before and after; add a second oracle on the same code; count the inputs each oracle discards or excludes. After two rounds with no failure and flat coverage, move to another part of the target. For long runs, collect failures by distinct signature rather than stopping at the first.

### 5. Shrink, classify, keep

Reproduce each failure outside the search loop and minimize it with the framework; keep the original if the minimized input no longer reproduces. Isolate the cause in the contract, generator, harness or implementation. Keep the concrete minimized values or operations as a regression case in the ordinary suite. Save the seed or path and tool version too, but seeds depend on framework versions. When fixing, preserve the intended assertion and input domain, and confirm the fix against the saved input.

## Completion

- **Model only:** each transition has an owner and a proof strategy or open question, each invariant an enforcement point, and each in-scope ordering a scenario. Include the chart for user-facing flows.
- **Test design only:** each selected claim has its step 2 record, a named runner and generator approach, and a stated budget, with no claim of execution.
- **Executed exploration:** report the property or target, the boundary and the evidence it was reached, command, tool version, budget, outcome, replay artifact, and remaining limits. Each failure has a minimized regression case or a named reproduction gap. Tell successful exploration apart from exhausted filtering, flaky setup, or a missing runtime. A bounded pass is behavior observed within the budget, not proof, and does not replace real-system integration checks.
