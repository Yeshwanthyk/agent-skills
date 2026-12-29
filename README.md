# Agent skills

Seventeen skills for Claude Code, Codex, pi, and other agents that read `SKILL.md` folders. All are manual: an agent works without them until you name one. Nothing routes to them or chains them.

| Skill | Use it to |
| --- | --- |
| [`invariants`](./skills/invariants) | Check state transitions with TLA+ and EveryState, Spock, tla-ts or Harrow, prove properties with Lean, test contracts with generated inputs, or build a rerunnable formal check for a project. |
| [`hillclimb`](./skills/hillclimb) | Make something measurably faster or better. Includes the checklist for vetting a performance number. |
| [`prototype`](./skills/prototype) | Settle a design or empirical question with a small throwaway experiment, judged against the project's principles and goals. |
| [`pause-safely`](./skills/pause-safely) | Stop cleanly with a resume note, or pick up from one. |
| [`viz`](./skills/viz) | Render a flow, statechart, call tree, diff or chart from a few lines of text. |
| [`recap`](./skills/recap) | Catch up on a chat: what's done, what's left, and what needs your call. |
| [`show-me`](./skills/show-me) | Explain a topic with diagrams and focused HTML. Also writes visual PR descriptions. |
| [`meat-review`](./skills/meat-review) | Review a diff, branch, or PR as a walk through the code that matters. |
| [`structure-review`](./skills/structure-review) | Audit code structure and propose fixes backed by evidence. |
| [`verification-skill`](./skills/verification-skill) | Build or fix a project skill that drives one real app surface. |
| [`sharpen`](./skills/sharpen) | Tighten a task before starting it, then do it. |
| [`reframe`](./skills/reframe) | Name what you're building with verified examples from related fields and rewrite the request. |
| [`extract-taste`](./skills/extract-taste) | Turn a site, image, video, or app into a live code canvas of its palette, fonts, type scale, and key elements. |
| [`unslop`](./skills/unslop) | Clean up prose, docs, PR bodies, and commits. |
| [`writing-for-agents`](./skills/writing-for-agents) | Write or review docs agents read: skills, `AGENTS.md`, `CLAUDE.md`. |
| [`agent-inbox`](./skills/agent-inbox) | Track work projects in an Obsidian vault: capture, log a session, catch up, triage, record a correction. |
| [`cowt`](./skills/cowt) | Set up copy-on-write git worktrees. Also delivers the `cowt` command. |

Name a skill to run it: `/viz` in Claude Code, `/skill:viz` in pi, `$viz` in Codex, or "use viz" in prose. Prose works because [`config/AGENTS.md`](./config/AGENTS.md), the host instructions, tells agents where to find a skill you name.

## Tools

The skills' own tools are written in [Blood](https://github.com/anomalyco/blood) and compile on first use, so install it. The rest are optional.

| Tool | Used by |
| --- | --- |
| Node.js and Chrome, to check and measure pages | `viz`, `extract-taste` |
| [`gh`](https://cli.github.com/) | `show-me` PR workflow, `recap` |
| [`calldiff`](https://github.com/tanishqkancharla/calldiff) (Node 22+) | `show-me`, `viz` |
| [`git`](https://git-scm.com/) and [Rust/cargo](https://rustup.rs/), which build [everystate](https://github.com/mattzcarey/everystate) for [TLA+](https://lamport.azurewebsites.net/tla/tla.html) checks; no Java | `invariants` |
| [Spock](./skills/invariants/references/model-checkers.md#spock) for native models, with Z3 for inductive proofs | `invariants` |
| [tla-ts](https://tla-ts.com) (`npm i -g tla`) for TypeScript models, [Harrow](https://github.com/Yeshwanthyk/harrow) for Python models | `invariants` |
| [Lean 4](https://lean-lang.org/), [Kani](https://model-checking.github.io/kani/), [Verus](https://github.com/verus-lang/verus), [CBMC](https://www.cprover.org/cbmc/), or [Dafny](https://dafny.org/) | `invariants` |

## Changing a skill

1. Edit the skill, then run `scripts/skills check`. It checks local links, names, and that the skill is manual-only in both formats: `disable-model-invocation: true` in `SKILL.md` for Claude Code and pi, `allow_implicit_invocation: false` in `agents/openai.yaml` for Codex.
2. After merging, run these from outside the repo: `gitgud update --global`, then `gitgud apply --global`, then `gitgud sync --global --dry-run` to verify. Enable a new skill first with `gitgud enable <name> --global`.

[`config/routing.md`](./config/routing.md) says which model to use for delegated work. [`config/locations.md`](./config/locations.md) says where things live on a machine.

## Credits

`writing-for-agents` is adapted from [mattpocock/skills](https://github.com/mattpocock/skills) (MIT). The `show-me` PR sections draw on its `pr` skill and on Dex Horthy's [humanlayer/skills](https://github.com/humanlayer/skills). `hillclimb`, `pause-safely`, `prototype` and `reframe` draw on the [Cursor pstack plugin](https://github.com/cursor/plugins/tree/main/pstack) (MIT), the [formal verifier](skills/invariants/references/formal-verifier.md) on its `create-formal-verification-skill` (0.15.27) and `maintain-formal-verification-skill` (0.15.36), and `tla-chart`'s rule loop and state-graph check on its `statechart` (0.15.36). The staged-delivery rules in [prove-it-works](skills/invariants/references/prove-it-works.md) draw on [Vuk97/forward-implementation-first](https://github.com/Vuk97/forward-implementation-first). `extract-taste` is from [ibelick/skills](https://github.com/ibelick/skills/tree/main/skills/extract-taste).
