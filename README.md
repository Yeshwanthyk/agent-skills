# Agent skills

Skills for Claude Code, Codex, pi, and other agents that read `SKILL.md` folders. Each skill works on its own. [`yesh-router`](./skills/yesh-router/SKILL.md) picks a skill for each task and applies the engineering principles in [`references/principles`](./skills/yesh-router/references/principles).

## Turn on powerball mode

Powerball mode sends `yesh-router` to the agent on every turn, so each task starts with a method. Set it up for each host.

### Claude Code

1. Build the output style from the installed router:

   ```sh
   python3 scripts/build-mode.py   # writes ~/.claude/output-styles/powerball.md
   ```

   It also installs the per-turn reminder: a `UserPromptSubmit` hook in `~/.claude/settings.json` that runs [`turn-reminder.py`](skills/yesh-router/scripts/turn-reminder.py) and adds one line asking the agent to re-match each new ask. Pass `--no-hook` to skip it. T3 Code runs the same `claude` binary, so it gets the hook too.

   When your login shell is not bash, it also sets `CLAUDE_CODE_SHELL` to a bash 4+ (`brew install bash` on macOS). Agents write bash; under an interactive zsh their commands fail on unmatched globs (a `?` in a URL), `echo ====`, unsplit `$VAR`, and `.zshrc` aliases like `ls=eza`. That was about 5% of Bash calls before the change. An existing `CLAUDE_CODE_SHELL` is left alone, and `--no-shell` skips this. It also warns when `timeout` is missing (`brew install coreutils`).

   It also sets `"attribution": {"commit": "", "pr": ""}`, so agent commits carry no `Co-Authored-By` trailer and PR bodies no "Generated with" line. `--no-attribution` skips this.

2. Link the worker subagent, so delegated steps start with the router loaded:

   ```sh
   ln -sfn "$PWD/config/agents/powerball-worker.md" ~/.claude/agents/powerball-worker.md
   ```

3. Add `"outputStyle": "powerball"` to `~/.claude/settings.json`, then restart Claude Code.

The status line segment in [`config/statusline`](./config/statusline) is optional. It shows which skills a session read.

### pi

Install the [pi-powerball](https://github.com/Yeshwanthyk/pi-powerball) extension (private repo), then restart pi:

```sh
pi install git:github.com/Yeshwanthyk/pi-powerball
```

It reads the router from `~/.pi/agent/skills/yesh-router/SKILL.md` and is on in every new session. Toggle it with `/powerball on` or `/powerball off`. To confirm it found the router, run `pi -p "/powerball status"`.

### Raiden

Sync `Yeshwanthyk/agent-skills` from `main`, folder `skills/`. In owner instructions use
`For nontrivial work call skill("yesh-router") first. Load each linked sibling by name before reading its files.`
Raiden lists descriptions and copies each requested folder separately. Loading the router brings its playbooks and principles. Loading `viz` brings the renderer.

### Per-turn reminder by host

| Host | Reminder |
| --- | --- |
| Claude Code, T3 Code | On, installed by `build-mode.py` |
| pi | The extension supplies the router |
| Codex | Not set up; check for a per-prompt hook first |

Use `python3 scripts/audit-sessions.py --days N` to inspect recorded skill reads. Header counts describe older sessions.

## Skills

| Skill | Use it to |
| --- | --- |
| [`agent-inbox`](./skills/agent-inbox) | Track work projects in an Obsidian vault when asked: capture, log a session, catch up, triage. |
| [`architect`](./skills/architect) | Pick a target architecture from the real contracts, call paths, and state ownership. |
| [`benchmark-checklist`](./skills/benchmark-checklist) | Check a performance number before you report it or act on it. |
| [`blast-radius`](./skills/blast-radius) | Find what a change could break beyond what grep shows. |
| [`correct`](./skills/correct) | Stop a mistake agents keep repeating in a repo, with types, checks, or tests. |
| [`diagnose`](./skills/diagnose) | Reproduce a bug, find the cause, and prove the smallest fix. |
| [`emphasis`](./skills/emphasis) | Lay out a status as a big-type board: colored pills, each with its action, asks pinned on top. |
| [`extract-taste`](./skills/extract-taste) | Turn any visual reference (site, image, video, or app) into a live code canvas of its palette, fonts, type scale, and key elements. |
| [`formal-verification-skill`](./skills/formal-verification-skill) | Build or fix a project skill that checks every named obligation in a high-risk area, at creation and on each use. |
| [`how`](./skills/how) | Explain how code works and why it was built that way, or teach it in plain layers. |
| [`invariants`](./skills/invariants) | Check state transitions with TLA+ and EveryState or Spock, prove properties with Lean, or test contracts with generated inputs. |
| [`meat-review`](./skills/meat-review) | Review a diff, branch, or PR as a walk: an interactive flow, then a few steps of the code that matters, sized to the change. |
| [`notify`](./skills/notify) | Get a Mac alert (chime and dialog) when a check, deploy, or background job finishes. |
| [`plan`](./skills/plan) | Turn a settled approach into ordered chunks with risks and proof. |
| [`recap`](./skills/recap) | Catch up on a chat: what's done, what's left, and what needs your call. |
| [`reflect`](./skills/reflect) | Pull reusable lessons out of a session. |
| [`reframe`](./skills/reframe) | Name what you're building with verified examples from related fields and rewrite the request. |
| [`research`](./skills/research) | Check external claims against primary sources and document the findings. |
| [`rex`](./skills/rex) | Drive Rex sessions, tabs, and panes. A stub that loads the guide from the installed `rex` CLI. |
| [`sharpen`](./skills/sharpen) | Tighten a task before starting it, then do it. |
| [`show-me`](./skills/show-me) | Explain a topic with diagrams and focused HTML. Also writes visual PR descriptions. |
| [`stopmotion`](./skills/stopmotion) | Freeze and restore a Linux guest, fork a repro, compare files or hand off an encrypted snapshot. |
| [`structure-review`](./skills/structure-review) | Audit code structure and propose fixes backed by evidence. |
| [`swarm`](./skills/swarm) | Run parallel agents for coverage, a solution race, or a best-of pick. |
| [`untangle`](./skills/untangle) | Refactor an area so what changes together sits together, and special cases fold into the design. |
| [`unslop`](./skills/unslop) | Clean up prose, docs, PR bodies, and commits. |
| [`verification-skill`](./skills/verification-skill) | Build or fix a project skill that drives one real app surface. |
| [`viz`](./skills/viz) | Render a flow, DAG, call tree, or call diff from a few lines of text. |
| [`writing-for-agents`](./skills/writing-for-agents) | Write or review docs agents read: skills, `AGENTS.md`, `CLAUDE.md`. |
| [`yesh-router`](./skills/yesh-router) | Pick the method for each task and apply the principles. |

Name a skill to run it: `/how` in Claude Code, `/skill:how` in pi, or "use how" in prose. Skills marked `disable-model-invocation: true` stay out of the agent's skill list, so reach them by name or through the router.

## Optional tools

None of these are required. A few skills call them when they are installed.

| Tool | Used by |
| --- | --- |
| Stopmotion CLI and Node.js 24.20+ | [`stopmotion`](./skills/stopmotion) |
| [`gh`](https://cli.github.com/) | `show-me` PR workflow |
| [`calldiff`](https://github.com/tanishqkancharla/calldiff) (Node 22+) | `show-me`, `viz`, `meat-review` |
| [`git`](https://git-scm.com/) and [Rust/cargo](https://rustup.rs/), which build [everystate](https://github.com/mattzcarey/everystate) for [TLA+](https://lamport.azurewebsites.net/tla/tla.html) checks; no Java | `invariants`, `formal-verification-skill` |
| [Spock](./skills/invariants/references/model-checkers.md#spock) for native models, with Z3 for inductive proofs | `invariants`, `formal-verification-skill` |
| [Lean 4](https://lean-lang.org/) | `invariants`, `formal-verification-skill` |
| [Kani](https://model-checking.github.io/kani/), [Verus](https://github.com/verus-lang/verus), [CBMC](https://www.cprover.org/cbmc/), or [Dafny](https://dafny.org/) | `invariants`, `formal-verification-skill` |

## Changing a skill

1. Edit the skill, then run `python3 scripts/check-skill-routing.py` to check links and router coverage.
2. Run `node tools/skill-map/build.mjs` to rebuild the skill map.
3. When you retire a skill, playbook, or principle, add it to `scripts/retired-names.json`.
4. After publishing, run `gitgud update --global`. For a new skill, check `gitgud status --global` and enable it if needed (e.g. `gitgud enable reframe --global`). Run `gitgud apply --global` and verify with `gitgud sync --global --dry-run`. Sync alone links the existing registry. Raiden syncs independently.
5. If you changed `skills/meat-review/assets/page.js`, push it, run `python3 skills/meat-review/scripts/meat_review.py pin <commit>`, then commit and push the pin. `pin` checks that jsdelivr serves the file, which needs the repo to be public. Until the pin matches, `--t3` pages inline page.js, which costs about 60 KB more.
6. To change the offline diff renderer that `--html` inlines (its version or languages), edit `skills/meat-review/scripts/build_pierre.mjs` and run it with `node`; it rewrites `skills/meat-review/assets/pierre/`.
7. If you changed `yesh-router`, run `python3 scripts/build-mode.py` and restart Claude Code. pi picks up the change on its own.

[`config/AGENTS.md`](./config/AGENTS.md) is the host instructions template. `python3 scripts/audit-sessions.py` reports how recent Claude Code and pi sessions used powerball.

## Credits

`research` and `writing-for-agents` are adapted from [mattpocock/skills](https://github.com/mattpocock/skills) (MIT). The `show-me` PR sections draw on its `pr` skill and on Dex Horthy's [humanlayer/skills](https://github.com/humanlayer/skills). The router, its playbooks and `reframe` draw on the [Cursor pstack plugin](https://github.com/cursor/plugins/tree/main/pstack) (MIT), `formal-verification-skill` on its `create-formal-verification-skill` (0.15.27) and `maintain-formal-verification-skill` (0.15.36), and `tla_chart.py`'s rule loop and state-graph check on its `statechart` (0.15.36). The staged-delivery rules in [sequence-verifiable-units](skills/yesh-router/references/principles/sequence-verifiable-units.md) draw on [Vuk97/forward-implementation-first](https://github.com/Vuk97/forward-implementation-first). `extract-taste` is from [ibelick/skills](https://github.com/ibelick/skills/tree/main/skills/extract-taste).
