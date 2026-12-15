---
name: recap
description: "Report progress since the last user message, check a worker, or restate the problem for alignment."
---

# Recap

Read-only. Use [resume](../yesh-router/playbooks/resume.md) for earlier sessions.

## Gather

Start at the last human message before this request. Include unresolved decisions from earlier. Check current PRs, runs, branches and workers relevant to the question. Distinguish reports from verified results and flag anything you couldn't check.

## Write

- **Alignment.** Restate the goal and underlying problem in the user's words. Surface the assumption most likely to change the work. For a restatement alone, stop here.
- **Status.** Lead with blockers or the requested worker's state. Account for each requested outcome, what changed for the user and what remains. Name work by purpose. Omit internal IDs unless needed to act.
- **Decisions.** Include only calls the user must make. Give the options, tradeoffs, recommendation and consequence of waiting. Put prerequisites and irreversible steps first.

Aim for under 180 words. Cut background before decisions. Use [emphasis](../emphasis/SKILL.md) for a requested board.

## Show

When a change is easier to see, use existing screenshots, video or a small [diagram](../show-me/SKILL.md) grounded in the work. State when a UI change lacks visual evidence. Give each fact once.
