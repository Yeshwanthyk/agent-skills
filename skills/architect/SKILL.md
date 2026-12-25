---
name: architect
description: Choose an architecture when a consequential design boundary is unsettled.
disable-model-invocation: true
---

# Architect

Settle a consequential design choice before implementation depends on it. If the choice is mechanical, say so and proceed.

## Ground

Read the implementation and tests. Name the decision, callers, current contracts, state owners, fixed constraints and gaps. Use [how](../how/SKILL.md) for mechanics and its [History](../how/SKILL.md#history) view when past constraints could change the choice.

## Sketch

- Write the caller's usage first: dominant calls, inputs, outputs and failures. Derive types and ownership from it.
- Design it twice. Sketch at least two structurally different shapes, even when the first looks sufficient; point fixes inside one shape do not count.
- Check each against [simplicity](../yesh-router/references/principles/simplicity.md) and the [design red flags](references/design-red-flags.md). When the design holds state or parses outside data, also check [state ownership](../yesh-router/references/principles/state-ownership.md) or [boundary discipline](../yesh-router/references/principles/boundary-discipline.md).
- Judge each as an agent contributor would change it: it sees only the files it opened, copies the nearest example and takes the shortest path that compiles. Prefer the design where a change that looks right from one file is right for the whole repo.

For a design handed to others, use the [candidate](references/candidate-template.md) and [rationale](references/rationale-template.md) templates. When competing full designs would change the decision, run swarm's [best-of](../swarm/SKILL.md#best-of) with the [runner prompt](references/runner-prompt.md).

## Deliver

Lead with the chosen shape and why it fits. Cover caller usage, types, module and state ownership, failure behavior, migration and rollout, and how each part gets verified. Include the rejected alternatives and open questions. An executor should be able to start from it.

An architecture-only request ends there. If implementation was requested, continue without a new approval step. When the code disproves the sketch, or workarounds and casts keep pointing at the same boundary, fix the design before adding exceptions.
