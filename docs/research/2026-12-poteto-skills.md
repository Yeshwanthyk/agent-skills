# Poteto skill review · 15 December 2026

**Recommendation.** Add Reframe, keep one formal verification route, and borrow the evaluation controls that catch accidental triggers. The next distinct capability worth considering is a Lean proof diagram when someone needs to inspect dependencies or trust assumptions.

Compared [pstack 0.15.51](https://github.com/cursor/plugins/blob/c0458dfddcfdf623f4dbba4d9a9421946462367f/pstack/.cursor-plugin/plugin.json) with [agent-skills at 8ee16e1](https://github.com/Yeshwanthyk/agent-skills/tree/8ee16e1/skills). The recommendations below are judgments based on the linked sources. Checks ran locally on macOS arm64.

## What changes the workflow

| Upstream evidence | Local decision |
| --- | --- |
| [Reframe](https://github.com/cursor/plugins/blob/c0458dfddcfdf623f4dbba4d9a9421946462367f/pstack/skills/reframe/SKILL.md) resolves ambiguity, teaches terminology and rewrites the brief. | Added [Reframe](../../skills/reframe/SKILL.md) on explicit request. [Sharpen](../../skills/sharpen/SKILL.md) still improves the approach and executes the task. The [paired cases](../../eval/cases/direct.toml) check that distinction. |
| [No-prose](https://github.com/cursor/plugins/blob/c0458dfddcfdf623f4dbba4d9a9421946462367f/pstack/skills/no-prose/SKILL.md) moves rules into executable checks and tests the value of remaining instructions. [Eval](https://github.com/cursor/plugins/blob/c0458dfddcfdf623f4dbba4d9a9421946462367f/pstack/skills/poteto-mode/playbooks/eval.md) adds comparison controls. | Keep [writing-for-agents](../../skills/writing-for-agents/SKILL.md) for pruning and [existing enforcement guidance](../../skills/yesh-router/references/principles/encode-lessons-in-structure.md). Updated [eval](../../skills/yesh-router/playbooks/eval.md) with negative controls, single-instruction comparisons and reversed judging order. A separate audit command would duplicate these until there is demand for repository-wide audits. |
| [Statechart](https://github.com/cursor/plugins/blob/c0458dfddcfdf623f4dbba4d9a9421946462367f/pstack/skills/statechart/SKILL.md) draws Lean proof dependencies and flags proof gaps. | [Lean guidance](../../skills/invariants/references/lean.md) already checks axioms, holes and witnesses. Consider a diagram for large proofs. Keep the existing [TLA+ chart runner](../../skills/invariants/references/model-checkers.md) for transition models. |
| [Pstack catalog](https://github.com/cursor/plugins/blob/c0458dfddcfdf623f4dbba4d9a9421946462367f/pstack/README.md) separates verifier creation from upkeep and runtime symptoms from captured traces. | [Formal verification](../../skills/formal-verification-skill/SKILL.md) already branches on create, audit and repair. [Diagnose](../../skills/diagnose/SKILL.md) already routes live symptoms and trace files separately. Keep those entry points. |

## What changed in the tools

- **Checked · [Spock 0.18.0](https://github.com/leostera/spock/blob/v0.18.0/crates/spock/SKILL.md).** The gift-card model expects a double credit. Default grading exits 0 for that violation. Raw grading exits 12. Even raw exit 0 can leave deadlock unchecked. [Runner regressions](../../skills/invariants/scripts/test_tla_chart.py) exercise both false passes. Use `check` for model suites and `test` for implementation test blocks.
- **Checked · [EveryState 0.4.12](https://github.com/mattzcarey/everystate/releases/tag/v0.4.12).** Progress failures name the property. The [checkout mutant](../../skills/invariants/assets/tla/checkout/test_checkout.py) ends in stuttering. The runner now identifies the selected rule and reports the repeated final state. `everystate test GiftCard.tla --expect safety` discovered only the baseline. An explicit manifest with both configs exercised the fix too.
- **Documented · [GPT-6.3 Astra prompting guidance](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.3-astra#prompting-best-practices), consulted 15 December.** Preserve task-specific constraints and isolate the effect of instructions. Removed repeated setup commands, stale version copies and duplicate chart instructions. Router construction and case lint were checked. The impact on Astra's answers remains unmeasured.

## Instruction cost

Checked on 15 December against the local snapshot immediately before the second cleanup. These are deterministic text sizes using tiktoken's `o200k_base`. Each row stands alone. They exclude tool framing, source investigation, generated diagrams, screenshots, caching and model replies. They do not establish billed usage or answer quality.

| Text loaded | Before | After |
| --- | ---: | ---: |
| Powerball body with paths expanded by [build-mode.py](../../scripts/build-mode.py) against the same checkout | 4,599 | 2,064 |
| [How](../../skills/how/SKILL.md), including frontmatter | 2,046 | 531 |
| [Viz](../../skills/viz/SKILL.md) basic flow, formerly including the graph grammar | 4,861 | 735 |
| Viz Gantt chart, formerly including the chart grammar, now including the output of `viz.py example gantt` | 3,499 | 843 |

Count each file or command output with `len(tiktoken.get_encoding("o200k_base").encode_ordinary(text))` and sum the inputs for the selected path. For Powerball, count from `# Yesh Router` onward. Absolute paths vary by installation. The [principle index](../../skills/yesh-router/references/principles.md) now loads on demand. Advanced diagrams may still require a [grammar section](../../skills/viz/references/grammar.md).

## Reproduce

Run from the repository root with Python 3.11+, Git, Cargo and Z3 for the inductive proof.

```sh
python3 scripts/check-skill-routing.py
python3 -m eval.skilleval lint
python3 -m unittest discover -s skills/viz/scripts/test
python3 skills/invariants/scripts/tla_chart.py --version
python3 skills/invariants/scripts/test_tla_chart.py
python3 skills/invariants/scripts/test_rule_coverage.py
python3 skills/invariants/assets/tla/checkout/test_checkout.py
```

The [gift-card walkthrough](../../skills/invariants/assets/tla/giftcard/README.md) shows the cross-engine replay. Its logs are examples. Application conformance requires observations from the actual application.

## Powerball continuity, December 15

Keep the router as the entry point. Test whether the host can carry one pointer and fetch the catalog only for substantial work. Keep direct commands, linked playbooks and principles available throughout the trial. The [eight cases](../../eval/cases/continuity.toml) cover a trivial lookup, historical rationale, a failing test, a stale handoff, performance, planning, review and a small Viz artifact.

### Budget and rollout

For the [mode experiment](../../eval/README.md#does-the-smaller-mode-work), the installed Claude style body measured 4,314 o200k_base tokens and the current checkout 1,907 when expanded under the same Claude skills path. The earlier table used the longer repository path. The experimental pointer measures 20 tokens. This measures persistent mode text only. The first router read, native catalog, tool output, cache traffic and subsequent turns matter for task cost. Pi's local formatSkillsForPrompt returned 15 visible entries for the checkout and zero for the manual-only staging copy. All 29 folders remained present. [Claude's invocation rules](https://code.claude.com/docs/en/skills#control-who-invokes-a-skill) retain direct slash commands for manual-only skills.

The adoption test compares installed preload, checkout preload, minimal and native discovery on the same tasks. Preserve successful outcomes, permission boundaries, and required playbook and principle use. Reject a variant that skips the failing test, trusts stale information, leaks the renderer into context or makes unauthorized edits. Inspect artifacts and total usage before choosing a default. Treat close results as inconclusive until repeated.

GitGud linked all 29 skills for each of Claude, Codex and Pi in a temporary home. A second sync preview had 87 unchanged links. Claude style generation and its check passed there. The [rollout steps](../../README.md#changing-a-skill) cover new selections.

Raiden's local collector accepted 29 skills, 240 files and 3,118,308 bytes with zero skips. Its four skill test files passed 28 tests. It lists every description and loads one folder per tool call. Manual-only flags do not reduce that catalog. Use [owner instructions](../../README.md#raiden) to load linked siblings. A deployed sync and end-to-end model behavior remain unverified.

[Semguard](https://github.com/leostera/semguard) fits the [Correct skill](../../skills/correct/SKILL.md) for a recurring violation expressible as a project rule. The [project examples](https://semguard.leostera.dev/llms.txt) include a Spock bug-model check. Static checks can enforce that example's presence. EveryState or Spock still needs to run the model. No plugin or global hook is needed for this guidance.
