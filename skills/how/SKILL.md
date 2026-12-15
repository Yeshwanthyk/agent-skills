---
name: how
description: "Trace how code works, explain why a decision was made, critique a design or teach a subsystem."
---

# How

## Investigate

Start at the caller or trigger. Follow one concrete input through the code and tests to its observable effect. Cite the symbols that own state, cross boundaries or change the outcome on failure. For a narrow lookup, stop at the answer.

For a map, identify owners and connect them with a representative path. For an inventory, name the registry or other source that bounds completeness. Compare alternatives on the same dimensions. Distinguish what you read from what you ran using [prove-it-works](../yesh-router/references/principles/prove-it-works.md).

## History

For “why”, locate the decision in today's code, then follow renames, blame and commits to the introducing change and later revisions. Check linked PRs, issues, docs and incidents for the constraint, tradeoff or rejected alternative. For more sources use the [source playbook](references/history/source-playbook.md).

Attribute intent only to a written record. Cite the passage, label [inferences](references/history/epistemics.md) and say what remains unknown or contradictory. If a change follows, name what the evidence says to preserve. When asked both how and why, explain the live behavior first.

## Teach

Start with the user's task. Walk a small example from the familiar part to the mechanism, then change one condition to show the edge case. Explain design choices from History. When the reader needs to track several moving parts, [show the flow](../show-me/SKILL.md#choose-the-form) in stages. Reuse one diagram with replay where available.

## Critique

When asked, explain the current design before judging it. Check [ownership and boundaries](references/critique-rubric.md) and whether [complexity](../yesh-router/references/principles/simplicity.md) solves a demonstrated problem. Tie each finding to code, consequence and a possible correction.

## Delegated investigations

When splitting the work, use only the matching brief for [tracing](references/explorer-prompt.md), [explanation](references/explainer-prompt.md), [critique](references/critic-prompt.md), [historical research](references/history/investigator-prompt.md) or [synthesis](references/history/synthesizer-prompt.md).

## Completion

Answer within the requested scope. Include the path or record the reader can check and any gaps that affect the conclusion. Explanation alone is read-only.
