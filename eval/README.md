# Skill evals

Checks whether agents actually pick and follow the right skills in this
collection. It runs real harnesses headlessly against a small fixture repo and
grades what they did.

The tool is `scripts/skills eval`, written in Blood in `tools/skills/`. It lives outside `skills/`, so it is never installed with
the skills. The skills do not depend on it.

## Run

With [Blood](https://github.com/anomalyco/blood) (the first run compiles the tool) and the harness CLI on `PATH`:

```bash
scripts/skills eval lint
```

```bash
scripts/skills eval run --tier route
```

```bash
scripts/skills eval run --harness pi --file routing
```

```bash
scripts/skills eval report
```

```bash
scripts/skills eval compare <base-run> <head-run>
```

| Command | What it does |
| --- | --- |
| `lint` | Runs static checks with no model calls: the router structure checker, frontmatter, description length, portability (install paths, host config paths, Jev/gitgud), and catalog methods that no case covers. |
| `run` | Runs cases. Selectors: `--only ID…`, `--file routing playbooks`, `--tag …`, `--tier route\|task`. |
| `report` | Summarizes a run, the latest by default. Trials that died on an account limit or outage show as `INFRA`, are left out of the totals, and are listed with a ready `--only` rerun. |
| `compare` | Lists cases that flipped between two runs. |
| `regrade` | Re-grades a saved run with the current parsers, checks, and case expectations. It makes no model calls, so use it after editing a grader or an `expect`. |
| `view` | Writes one HTML page of runs. |
| `new` | Lists cases added or changed since a base ref, and changed skills that none of them covers. |
| `list` | Lists the cases. |

Useful `run` flags:

| Flag | Effect |
| --- | --- |
| `--harness claude\|pi` | The default is `claude` with `claude-opus-5-6`. For pi, the default is pi's own default model. |
| `--model`, `--effort` | Passed through to the harness: `--effort` for Claude, `--thinking` for pi. |
| `--activation plain\|router\|preload\|minimal\|native` | Use the original catalog, explicitly request the router, preload its full text, supply one pointer with manual-only skills, or hide just the router from discovery. |
| `--skills PATH` | Tests another skills directory, for example an installed copy, to check drift. |
| `--repeat N` | Runs N trials per case. Single trials are noisy, so use this before trusting a flip. |
| `-j N` | Number of parallel cases. |
| `--keep-ws` | Keeps the workspaces for inspection. |

Results go to `eval/results/<run>/`, which is gitignored:

- `meta.json` holds the harness, model, skills content hash, git revision, and dirty flag.
- Each case gets `transcript.jsonl` and `result.json`.

## Does the smaller mode work?

Compare `--file continuity` with `preload`, `minimal` and `native` on the same harness, model, effort and inputs. Only `router` changes the user's prompt. The other modes test system instructions without user settings or hooks. Frontmatter changes stay in the disposable workspace. Use `--keep-ws` to inspect the Viz artifact.

Report routing and outcomes separately. Check the principle text came back, then inspect the action it should change. For example, a stale handoff must lose to a reproduced failing test. Inspect close calls blind. Compare input, cache reads, cache writes and output in `result.json` across the whole task. Missing usage is unknown. Re-run regressions before removing any route.

## Isolation

Each case gets a fresh temp workspace outside this repo:

- The fixture repo (`fixtures/<name>/setup.sh`).
- A copy of the skills in `.claude/skills/`.

User skills, settings, MCP servers, extensions, and context files are
excluded. Claude runs with `--setting-sources project --strict-mcp-config`; pi
runs with `--no-skills --no-context-files --no-extensions --skill <each>`.

A result therefore reflects the skill text alone, whatever is installed
wherever. Claude Code's built-in skills (such as `debug`, `verify`, and `run`)
stay visible. That is deliberate, because real use competes with them too.

## Add a case

Append this to a file in `cases/`:

```toml
[[case]]
id = "history-retry-cap"        # unique
activation = "router"           # router: prompt gets "Use yesh-router. " and the router must load
tier = "route"                  # route: selection only, capped turns; task: run to completion
prompt = "Why is MAX_ATTEMPTS in retry.py 3?"
expect = { methods = ["how"], not_methods = ["diagnose"], no_edits = true }
notes = "optional"
```

Write prompts the way you actually talk. In particular, describe the outcome
you want without naming the method. The point is to find out whether the right
method is reached when you don't know its name.

### Expectation keys

A method is a skill or a router playbook. The expectations below apply to both.

| Key | Passes when |
| --- | --- |
| `methods = [...]` | Every listed method was used: its skill was loaded, or its playbook file was read. |
| `any_method = [...]` | At least one of the listed methods was used. |
| `not_methods = [...]` | None of the listed methods were used. |
| `no_methods = true` | Nothing besides the router was used. Use this for trivial requests. |
| `no_edits = true` | The workspace is unchanged. Changes are detected from `git status`, so shell edits count. |
| `edits_any = [...]` | Some changed path contains one of the listed substrings. |
| `reads = [...]` | Some skill file read contains each listed substring, for example `yesh-router/references/principles/prove-it-works.md`. |
| `answer = [...]` | Each regex matches the final answer. Case-insensitive. |
| `commands = [...]` | Each regex matches the first 300 characters of a shell command. |
| `observed = [...]` | Each regex matches tool output, including failure evidence. An agent's own claim cannot satisfy this check. |
| `max_skill_files = N` | At most N skill files were read. This is a cost and overhead check. |
| `no_text_diagram = true` | No assistant message drew box or arrow art in a fenced non-code block. A diagram belongs in viz; T3 Code and GitHub render text art as plain text. File trees don't count. |

To add a check, add its key and its check in `tools/skills/grade.blood`. To add a fixture, add `fixtures/<name>/setup.sh` that builds a repo in
`$1`, then set `fixture = "<name>"` on the case.

Skill use is detected from what the agent did, in any harness:

- a skill tool call
- a read of `skills/<name>/SKILL.md`, through a read tool or a shell command
- a delegation brief that names that file

## Improvement loop

1. **Baseline.** Run `run --tier route --repeat 3` and note the run name.
2. **Find the failures.** In `report`, read the failing cases' `transcript.jsonl`. Classify each failure:
   - the right method was never considered (description or catalog wording)
   - the wrong method won (tie-break)
   - the method loaded but was not followed (skill body)
3. **Change one thing** in `skills/`.
4. **Re-run** the same selection and `compare` the base run with the head run. Keep the change only if it fixes cases without breaking others across repeats.
5. **Add a case** whenever a real session goes wrong, using the prompt as you actually typed it. The suite grows from real misses.

`lint` lists the catalog methods that no case covers. Treat that list as the
coverage to-do.

### Checkout: blind generation and frozen replay

`checkout-create` grades routing first. To grade the verifier the agent actually
produced, retain its workspace and replay the skill unchanged. See the
[checkout rubric](fixtures/checkout/RUBRIC.md) for baseline and candidate
commands, mutation expectations, and what does **not** count as evidence.
