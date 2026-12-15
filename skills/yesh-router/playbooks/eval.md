# Evaluate a skill or prompt

Use when a behavior change needs evidence before adoption.

When the repo has an eval harness, use it rather than hand-running workers; in agent-skills that is `python3 -m eval.skilleval` (`list`, `lint`, `run`, `compare`, `report`), with cases in `eval/cases/*.toml`. Add a case for the behavior under test before running it.

Before running, choose [observable checks](../references/principles/prove-it-works.md), exclusions and the result that would justify adoption. Pair the unchanged and revised prompts on the same tasks, model and reasoning settings. For a new trigger, include a neighboring request that should leave it idle. For a disputed instruction, remove just that instruction and compare outcomes.

Follow the [delegation contract](../references/delegation.md). Use separate workspaces, natural requests and the same raw inputs. Keep variant labels, expected answers and grading criteria out of the worker's view.

Grade artifacts and behavior first. For subjective differences, have an independent judge compare anonymized results against one rubric. Reverse the order for close calls and treat a reversal in preference as inconclusive. Preserve failures, missing runs and any differences in conditions.

When the result is a score or rate you will trust or report, read [explain-the-number](../references/principles/explain-the-number.md). Report the tested cases, observed outcomes, changes made, and limits. A small sample can expose a regression; it cannot establish universal superiority. Read the [session-records contract](../references/session-records.md) only when using transcripts.
