---
name: recap
description: "Report progress since the last user message, check a worker, or restate the problem for alignment."
disable-model-invocation: true
---

# Recap

Read-only. For earlier sessions, read their logs as leads and check them against live git state.

## Gather

Run this first, and write from what it prints:

```sh
<recap>/scripts/recap            # work since the last turn began
<recap>/scripts/recap --all      # the whole session
<recap>/scripts/recap ID --no-pr # a worker, by session or agent ID
```

It reads the session's own log and the live git and pull request state, so skip re-running those. A restatement of the goal needs only the conversation.

- LAST REPLY is a claim. Call something verified only when CHECKS or the live state shows it.
- Look up only what the question still needs: anything under NOT CHECKED, a check marked `exit hidden` whose output line doesn't settle it, a worker still running.
- If it finds no log, use the conversation, `git status` and `gh pr view`.

## Write

- **Alignment.** Restate the goal and underlying problem in the user's words. Surface the assumption most likely to change the work. For a restatement alone, stop here.
- **Status.** Lead with blockers or the requested worker's state. Account for each requested outcome, what changed for the user and what remains. Name work by purpose. Omit internal IDs unless needed to act.
- **Decisions.** Include only calls the user must make. Give the options, tradeoffs, recommendation and consequence of waiting. Put prerequisites and irreversible steps first.

Aim for under 180 words. Cut background before decisions. Use [viz](../viz/SKILL.md) for a requested board.

## Show

When a change is easier to see, use existing screenshots, video or a small [diagram](../show-me/SKILL.md) grounded in the work. State when a UI change lacks visual evidence. Give each fact once.
