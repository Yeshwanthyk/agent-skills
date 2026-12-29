---
name: meat-review
description: "Review a diff, commit, branch, PR, or uncommitted change as an abridged reading of what to read, why, and the risks, in chat, a T3 page, or kvim. Also supplies visual PR excerpts."
disable-model-invocation: true
---

# Meat review

A **reading** walks a reviewer through a change: the flow it runs through, drawn by [viz](../viz/SKILL.md), then a few numbered steps, each one idea with the question to answer, the lines that show it, and findings beside them. You supply judgement as JSON. [`scripts/meat-review`](scripts/meat-review) does the rest: it numbers the diff, finds moves and changed tests, checks your answer against git, and draws the code from the real files.

Run it from inside the repository. The first run compiles it and needs [Blood](https://github.com/anomalyco/blood). `<mr>` is this skill's directory.

## 1. Pick the comparison

| The user means | Scope flags |
| --- | --- |
| uncommitted work (default) | none (HEAD → working tree, untracked included) |
| one commit | `--ref SHA^!` |
| a branch or PR | `--ref main...HEAD` (or the PR's base/head) |
| one file of any of these | add `--file PATH` |

Use the same flags for every command below.

## 2. Pick the depth

```bash
<mr>/scripts/meat-review triage [scope]
```

It prints each file's size, the functions touched, and the contracts its path hints at. The hints are not the decision.

| Tier | When | What you write |
| --- | --- | --- |
| **S** | one idea: a fix in one function, a config or docs change, a rename | summary, kept ranges, findings, tests; no flow |
| **M** | a few moving parts in one area | a flow and 3–6 steps |
| **L** | crosses a boundary: schema, wire format, auth, concurrency, many callers | as M, plus the callers and consumers outside the diff |

When the change is only generated files, formatting or renames, say so in one sentence and stop.

## 3. Write the reading

```bash
<mr>/scripts/meat-review prompt [scope] -o /tmp/meat-review/prompt.md
```

Read the whole file: the [rubric](references/rubric.md), the reviewer's [taste](references/taste.md), detected moves, changed tests, then every patch with its file line numbers. Where a patch was left out, the file says how to read it. When a judgement depends on code outside the diff, read that code first.

Write the JSON the rubric describes to `/tmp/meat-review/reading.json`. Leave out what the tool fills in:

- **Files**: list the ones you judged. Generated files, tests, docs and pure renames are added for you. `kind` and `verdict` are optional; a file with a `keep` counts as core and worth a look unless you say otherwise.
- **Tests**: give `id` from the prompt's list (`t1`), `verdict`, `proves` and `why`. File, line and name are filled in. Judge each from the fixtures, mocks and code under test.
- **Findings**: `id` is optional, but a short name is easier to say in chat.

Apply every taste section to the new code and report what it introduces or worsens as `quality` or `structure` findings, including code that copies a weak local pattern.

Run the touched tests, type checker or linter when a claim turns on the result. Name the command and its result in the finding.

## 4. Show it

| Host | Command | Then |
| --- | --- | --- |
| T3 Code | `show READING.json [scope] --page /tmp/meat-review/reading.html` | pass that `path` to `html_preview`, fix any console error, then pass it to `html_render` with the previewed `contentHeight` |
| Claude Code, Codex, OpenCode, pi | `show READING.json [scope]` | paste the output as printed; code in the reply comes only from it |
| kvim, when `~/.config/kvim/bin/review` exists | also `publish READING.json [scope] --author <your agent name>` | give the user the command it prints |

`show` checks the reading first. On errors it prints each one and exits 1: fix them and rerun. Lines starting `note:` are for you: cover each uncovered file and unjudged test, make one more pass over a reading that shows too much or half a move, then accept what remains. A flow citation note about a removed node is expected, since its line is in the old file.

Above or below the reading write at most two sentences: what the change does, and the step to read first. Code past the line budget is listed by id; print one with `--only s2.1`.

## 5. Take feedback

Every step (`s2`), range (`s2.1`) and finding has an id. When the user replies with ids, answer, edit `reading.json`, and run `show` again: the whole reading on a T3 page, or `--only` the changed step in chat. Code changes are separate work; after them start again from step 2.

When feedback states a preference that should hold next time, ask once whether to keep it, then:

```bash
<mr>/scripts/meat-review taste add --section Quality --text "Flag Y because Z"   # add --repo for this repository only
```

## PR descriptions

The [visual PR workflow](../show-me/references/visual-pr.md) takes its excerpts from a reading of the PR's `base...head`: `show READING.json --ref base...head --only s1.2`.

## Completion

Done when `show` exits 0 with no uncovered file or unjudged test, the reading is in the user's host, and every claim in a finding or note was checked against code you read.

The approach and rubric come from [meat](https://github.com/boldsoftware/meat) ([Apache-2.0](references/meat-LICENSE)).
