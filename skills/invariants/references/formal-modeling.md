# Formal Modeling

Use this branch when critical or concurrent behavior remains ambiguous after the transition model, or when a property must hold for every case in a stated scope rather than the cases someone wrote.

## Model

Capture:

- state variables and ownership
- initial state
- named transitions with guards and effects
- safety invariants
- progress properties where completion or eventual delivery matters
- representative witnesses for success, retry, recovery, and concurrent ordering; when production operations can overlap, model at least two participants and show that overlap is reachable

Keep the model at the smallest boundary that contains the invariant.

## Rules

- **True to the code.** Each variable and transition cites the file and symbol it models, and uses this repo's names. A step the model treats as atomic is atomic in the code: one lock, one transaction, no `await` or I/O inside it.
- **Able to fail.** Show each property going red on a broken variant of what it guards (a removed guard, a reordered write, a dropped retry check), then restore. A check never seen red proves nothing.
- **Findings stay findings.** When the current design or code breaks the property, report the counterexample. Keep the property and the model as stated; fix product code only when asked.
- **Scoped.** Every result names its reach: sampled traces, every trace up to a bound, every input up to a bound, or every input. List the assumptions (bounds, fairness, axioms, trusted code) it rests on.
- **Every rule judged.** Inventory safety and progress promises before reading the config. For TLA+, require a verdict for every inventory row using the [runner’s coverage guard](model-checkers.md).
- **Plain.** State the property and the harm in one sentence each. Tell a counterexample as a numbered sequence of steps in the user's nouns when the flow has a statechart ("you walk away, then open it on your phone"), each step citing the code symbol it runs; otherwise in the code's nouns.

## Choose the tool

Read the reference for the claim you need to check.

| Property shape | Tool | First command | The counterexample | On the statechart |
| --- | --- | --- | --- | --- |
| Bad ordering in a user-facing flow, a race, a retry, recovery | **TLA+ / EveryState** ([model-checkers](model-checkers.md)) | `tla-chart run Spec.tla --require-rule Safe --viz chart.viz` | Shortest trace, one numbered step per action: actor, action, node hop, changed variables | A `!` path along the hops, ending at the `fails:` harm node; the runner writes it |
| Progress: a request eventually completes, nothing waits forever | **TLA+ / EveryState** with fairness (`PROPERTY` in the cfg) | `tla-chart run Spec.tla --require-rule EventuallyDone` | A repeating cycle or a final state that persists forever | A `!` path ending at the node the user waits on, narrated as a loop |
| Typed model or a requested port | [Spock](model-checkers.md#spock) | `spock check Spec.spock --model NAME --ignore-expect` | Failing execution for this instance | Mark by hand, or use the paired pipeline when both specs exist |
| A Python state machine or `asyncio` flow, checked from Python | **Harrow** ([python](python.md#races-and-state-harrow-verify)) | `harrow verify model.tla.py --format text` | Shortest trace of actions | Mark by hand, or export TLA+ and use the runner |
| A TypeScript state machine or async flow, checked from TypeScript | **tla-ts** ([typescript](typescript.md#state-and-races-tla)) | `tla model.tla.ts` | Shortest trace of actions | Mark by hand |
| A Blood transition function, checked from Blood | **`verify`** ([blood](blood.md#model-checking)) | `blood test model_tests.blood --engine native` | Trace of actions in the failed test | Mark by hand |
| A Rust transition function keeps the invariant for every state and event | **Kani** ([code-verifiers](code-verifiers.md)) | `cargo kani --harness step_keeps_invariant` | `VERIFICATION:- FAILED`, the failed assertion, and with `--concrete-playback=print` the concrete state and event as a unit test | One `!` edge: from the state's node, on the event, to the harm node |
| A pure function or algorithm holds for every input and length, or an executable spec is needed as an oracle | **Lean 4** ([lean](lean.md)) | `lake build` | No trace: a goal that does not close | Nothing to draw; a clean check leaves the stories plain, with no bound |

Use Kani on atomic steps. Model concurrent interleavings separately ([Kani feature support](https://model-checking.github.io/kani/rust-feature-support.html)).

When no verifier runs on the code's language, say so, and test the real code with generated inputs (the Property branch) rather than a hand model of the function.

For a state machine, look for reachable counterexamples with a model checker first. For a guarantee beyond the bound, use Spock's inductive proof when the property fits, or choose a proof tool such as Lean. An induction failure can describe an unreachable state. Check reachability before reporting a defect.

## Feed generated tests

Report model verdicts, source findings and application replay separately. For a fix, [hold the comparison inputs constant](https://github.com/statelyai/skills/blob/b9167d8/skills/stately/README.md). Recheck the same properties, bounds and events, then replay the original failure. If any inputs change, label the comparison partial.

Link each property to a generated check or say why none applies. For model-only work, describe the check. When implementation is in scope:

- **Property or fuzz test.** Generate the model's operations against the real entry point and assert the invariant after each transition. Reuse a [symbolic harness](code-verifiers.md) where possible.
- **Regression.** Replay the counterexample on the application. Keep a reproduced defect as a test. If results differ, isolate the first divergence in the model, harness or code before changing any of them.
- **Differential test.** Compare an executable model and the code after each operation. For state machines, [check the recorded observations](model-checkers.md#check-the-code-against-the-model) against the spec and locate where the fixed model rejects the bad trace.

## Report on the statechart

Mark each story and counterexample on the original chart using the [statechart conventions](model-checkers.md#statechart-conventions). For TLA+, use the [gift-card example](../assets/tla/giftcard) to generate the marked chart. For other tools, annotate it from the trace. Render the result and report each disagreement with the model, including missing edges.

## Structured Machine Spec

When no modeling tool fits, express the same packet as a structured spec:

```text
variables
initial state
transition table: from, trigger, actor, precondition, write, publication, recovery
reachability from the initial state
concurrent transition pairs and ordering behavior
invariants and enforcement locations
counterexample candidates and their prevention mechanism
scenario traces
boundary test matrix
```

## Completion

The model parses and typechecks, each property has been seen red on a broken variant, and the report states each result's reach and assumptions. Each counterexample has replayed on the code or is named as a modeling gap, and connects to a design correction and a regression case. Each verified property names its linked property or fuzz test, or says why none applies. Every rule has a verdict. When a statechart exists, it is re-rendered with every story marked as clean, failing, fixed, or unreached, and each step or arrow where chart and model disagree is resolved or reported.
