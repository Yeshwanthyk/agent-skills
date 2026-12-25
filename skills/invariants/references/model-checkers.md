# Model Checkers

Use the project's spec language. For a new interleaving model, start with TLA+. For a typed model or port, use [Spock](#spock). Turn counterexamples into [code replays](formal-modeling.md#feed-generated-tests).

[The runner](../scripts/tla-chart) owns both pins. Read them with `tla-chart --version`. It builds EveryState with Git and Cargo and verifies Spock's release archive by SHA-256. To reuse matching binaries, set `EVERYSTATE` or `SPOCK` to their paths. Exit 3 reports the missing prerequisite and its fix.

## TLA+ with EveryState

Start with [Skeleton.tla](../assets/tla/Skeleton.tla) and [its config](../assets/tla/Skeleton.cfg). Choose the smallest bounds that reproduce each scenario, including the known failure. Report bounds and constraints with the verdict. A smaller rerun answers a narrower question.

```sh
<invariants>/scripts/tla-chart run Spec.tla --require-rule Safe --viz chart.viz --fix Fixed.cfg
```

**Coverage.** Pass `--require-rule NAME` for each independently inventoried invariant or progress property. Both configs need named rules. A fix must retain all baseline rules, including deadlock checking if enabled. The runner removes each violated safety rule and reruns, then checks each progress property separately. Report `holds`, `broken` with a trace, or `not checked` with the reason for every rule.

Use `everystate test` to run a suite against expected outcomes. For a fix sharing the original module, pair the spec and config explicitly in the manifest. Directory discovery pairs `Spec.tla` with `Spec.cfg` and `Spec.*.cfg`, so it misses a name like `SpecFixed.cfg`. Check the reported cases against the inventory.

### Check the code against the model

Log the initial state, then one JSON line where each action takes effect, e.g. `{"action":"Answer","params":["t1"],"state":{"credits":1}}`. Omitted fields are unconstrained. Run `tla-chart conform run.jsonl Spec.tla`. Exit 0 admits the observations, 12 admits them and breaks an invariant, and 20 identifies the first unmatched line. Check the instrumentation before allowing hidden steps or stuttering.

For TypeScript, regenerate `tla-chart types Spec.tla -o spec.types.ts` with the spec. Use `Step` at the logging boundary and exhaustively handle `State` variants. The inferred values reflect the explored bounds. Use the declared production domain for values beyond them.

### Statechart conventions

Use these conventions for the [intended flow](../SKILL.md#1-model).

- **Chart variable.** One variable, `ui` by default (`--chart` to rename it), maps each actor to the id of the chart node it is on: `ui = [t \in Tabs |-> "form"]`. A single-actor flow can use a plain string. Every value it takes must be a node id on the chart.
- **Named actions.** Write `Next` as a disjunction of named actions (`\E t \in Tabs : Press(t) \/ Answer(t)`), named after the chart's edges. Otherwise every step is named `Next`.
- **End states.** A state with no step out is a deadlock, which the checker reports. A stuck user is a harm; a finished flow is not. Add `Done`, true only when every actor is on an end node and changing nothing (`Done == \A t \in Tabs : ui[t] \in {"credited", "rejected"} /\ UNCHANGED vars`), and keep deadlock checking on.
- **Outcome nodes.** A chart node that is not an actor's position, such as "two tabs: one credit, one refusal", carries a `state:` detail line with a TLA+ predicate. Every other node is reached when some actor's `ui` equals its id.
- **Harm nodes.** The node for what the user wrongly sees when an invariant breaks carries `fails: <InvariantName>`. A broken rule with no harm node gets one added (`violated_<Rule>`, or "Stuck: no step out" for deadlock).
- **Fix.** A second config with the fix switched on (a `Fix` constant), or `--fix` pointed at a fixed copy's config.
- **Layout.** The chart may use viz's start dot (`[*] -> form`), `tone` categories, and `group` boxes for phases ([grammar](../../viz/references/grammar.md#views)). The script keeps those lines, and checks the start dot against the model's initial states.

With `--viz`, the script asks for the full state graph (`-dump dot,actionlabels`) and for the states where each `state:` predicate holds, then compares the model with the chart. Investigate each difference against the code and the intended flow.

| Comparison | Report | Mark in `chart.checked.viz` |
| --- | --- | --- |
| A story's actor walks its drawn nodes in order, consecutively, to its end node, in the current model (and the fixed one) | `works` | plain |
| The same, only in the fixed model | `fixed` | `+` on the story and its leaf |
| The end node is reached, but only by another route | `reached only via a > b > c, not the drawn path` | `?` on the leaf, and the story ends `=|` (stopped before its end) |
| The end node is never reached | `unreached`: a modeling gap, or the outcome the bug prevents | `?` on the leaf, and the story ends `=|` |
| A rule breaks | its counterexample | a `!` path along the last mover's hops to the harm node, one `!` replay step per trace step |
| The model takes a step the chart has no arrow for | `a -> b by Action: no arrow on the chart` | a `!undrawn_a_b` path |
| The chart draws an arrow or a node the model never reaches | `the model never takes this arrow` / `never reaches this node` | the story through it is `?` |
| The model puts `ui` on an id the chart lacks, or starts elsewhere than `[*]` | `not a node on the chart` / `starts on x` | — |

Report missing edges in both directions. Check whether the gap belongs to the chart, the model or the code. `SYMMETRY` and `VIEW` retain one representative per class. Above `--graph-limit`, the runner compares only the shortest witness per story and skips edge coverage. Render the result with [viz](../../viz/SKILL.md). For `run`, exit 0 means the final rules hold, 1 reports a violation and 2 an error or unchecked rule.

## Spock

Select one model per runner invocation. Use `spock check Spec.spock` for the whole suite. A green suite can include expected violations. For the actual verdict, use `--ignore-expect` and inspect `outcome` and `unchecked` in each JSON line.

| Question | Command |
| --- | --- |
| Does the selected instance violate a rule? | `spock check Spec.spock --model NAME --ignore-expect --json` |
| Is safety inductive? | `spock prove Spec.spock --model NAME --ignore-expect --json`. Add `--solver z3` when Z3 is installed: it closes some obligations the built-in solver leaves `unknown`. Require nonempty obligations, all proved, and no unchecked scope. Check failed induction steps for reachability. |
| Does a recorded execution match? | `spock trace Spec.spock run.jsonl --model NAME` with `--require-actions` and `--require-fields` for the promised observations |
| Does an implementation pass the spec's test blocks? | `spock test Spec.spock` |

For a port, match state, guards, actions, bounds and properties first. Use the [gift-card pipeline](../assets/tla/giftcard/README.md#unified-spock--everystate-pipeline) to compare verdicts, replay a known violation and check recorded traces. For replay alone, use `bridge`. Map differing action names with `--action-map` and select shared observations with `--fields`. Agreement on one trace leaves other paths open.
