# Evaluate a skill or prompt

Use when a behavior change needs evidence before adoption.

Use the repo's eval harness when it has one. In agent-skills that is `scripts/skills eval` (`list`, `lint`, `run`, `compare`, `report`), with cases in `eval/cases/*.toml`. Add a case for the behavior before running it.

- Decide first which result would justify adoption.
- Pair the old and new prompts on the same tasks, model and reasoning settings, in separate workspaces. For a disputed instruction, remove only that instruction.
- For a new trigger, include a neighboring request that should leave it idle.
- Keep variant labels, expected answers and grading criteria out of the worker's view.
- Grade artifacts and behavior first. For subjective differences, have an independent judge compare anonymized results, then reverse the order; a flipped preference is inconclusive.
- Report failures, missing runs, spread across trials and differences in conditions. A small sample can expose a regression; it cannot establish superiority.

Runs follow the [delegation contract](../references/delegation.md).
