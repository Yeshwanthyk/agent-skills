---
name: yesh-router
description: "Route nontrivial work to skills, playbooks and principles."
---

# Yesh Router

## Run

- Once loaded, match each new ask or scope change to Triggers. A direct invocation wins. Ignore names in quoted material. Read the matching method and apply its linked principles at the decision. Reuse loaded instructions. Handle small, settled work directly.
- On hosts that fetch one skill at a time, call the skill tool with the sibling folder name before following a link into that folder. Playbooks and principles live under `yesh-router`.
- Follow the notes linked at the decision. For nontrivial work outside a method, consult the [principle index](references/principles.md) and open only matching notes.
- Track progress internally. Preserve completed work when the user steers. After a context gap recover the goal, current step and outstanding proof from the thread or [session records](references/session-records.md).
- Stay within the user's authority for edits, credentials and external actions. Make reversible choices and disclose material assumptions. Ask for missing goals, product direction or consequential irreversible choices.
- Follow the nearest repo precedent. For changes mixing behavior and refactoring, check [change shape](../plan/references/change-shape.md).
- Before delegating read the [contract](references/delegation.md) and [routing table](references/routing.md). Wait for approval when the contract requires it.
- Verify on the real surface. For UI, inspect light and dark screenshots beside any supplied reference. Before pushing, run [structure-review](../structure-review/SKILL.md).
- Check Replies in `$AGENT_INBOX/mistakes.md` (default `~/agent-inbox`). On correction use [agent-inbox Record](../agent-inbox/SKILL.md).

## Triggers

Use one main method plus any needed for distinct subtasks. Respect *On request* entries. Every PR description follows the [visual PR workflow](../show-me/references/visual-pr.md). A draft stops at the draft.

**Understand and diagnose**
- how code works, where it lives, why a decision was made (History), teach me (Teach) → [how](../how/SKILL.md)
- bug, crash, stuck job, trace or profile → [diagnose](../diagnose/SKILL.md)
- pick up earlier sessions → [resume](playbooks/resume.md)
- external facts, docs or research → [research](../research/SKILL.md)

**Shape and plan**
- unsettled design, ownership or data model → [architect](../architect/SKILL.md)
- state, races, recovery, lock or pin versions, replay, TLA+, EveryState, Spock, property tests or fuzzing → [invariants](../invariants/SKILL.md)
- *On request:* reframe into sourced expert terms → [reframe](../reframe/SKILL.md)
- *On request:* sharpen the task, then execute → [sharpen](../sharpen/SKILL.md)
- plan, breakdown or handoff for a settled approach → [plan](../plan/SKILL.md)
- try a design in a throwaway run → [prototype](playbooks/prototype.md)
- extract a visual reference or build from taste/ → [extract-taste](../extract-taste/SKILL.md)

**Measure**
- one-off slowdown or regression → [perf-issue](playbooks/perf-issue.md)
- sustained improvement toward a target → [hillclimb](playbooks/hillclimb.md)
- vet a performance number before using it → [benchmark-checklist](../benchmark-checklist/SKILL.md)

**Review and verify**
- review a diff, commit, branch or PR → [meat-review](../meat-review/SKILL.md)
- review structure or maintainability → [structure-review](../structure-review/SKILL.md)
- refactor or decouple an area → [untangle](../untangle/SKILL.md)
- what could this change break → [blast-radius](../blast-radius/SKILL.md)
- create, audit or repair a project skill that drives the app → [verification-skill](../verification-skill/SKILL.md)
- create, audit or repair a reusable formal check → [formal-verification-skill](../formal-verification-skill/SKILL.md)
- compare agent behavior across skill changes → [eval](playbooks/eval.md)

**Coordinate**
- fan out, race or combine candidates → [swarm](../swarm/SKILL.md)
- substantial work without a matching playbook → [figure-it-out](playbooks/figure-it-out.md)
- *On request:* agent-inbox or the vault → [agent-inbox](../agent-inbox/SKILL.md)
- coordinate a program, migration or multiple owners → [orchestrate](playbooks/orchestrate.md)
- commit, push, PR, merge, deploy or cleanup → [ship](playbooks/ship.md)
- decision trail or review later (alongside the task) → [decision trail](references/decision-trail.md)
- Rex tabs, panes, terminal output or dbbie → [rex](../rex/SKILL.md)
- Stopmotion / freeze or fork an Unkernel guest / resume or share a Stopmotion snapshot → [stopmotion](../stopmotion/SKILL.md)
- alert me when work finishes → [notify](../notify/SKILL.md)
- *On request:* pause or stop safely → [pause-safely](playbooks/pause-safely.md)
- status, a bare `?`, worker progress or restate the issue → [recap](../recap/SKILL.md)

**Explain and write**
- show me, draw or sketch → [show-me](../show-me/SKILL.md)
- status board or visual handoff → [emphasis](../emphasis/SKILL.md)
- viz, visualize, interactive diagram or chart → [viz](../viz/SKILL.md)
- unslop, trim prose, summarize an answer or use plain mode (“bro”) → [unslop](../unslop/SKILL.md)

**Improve the method** (*on request*)
- lessons from a session or build my mode → [reflect](../reflect/SKILL.md)
- prevent repeated agent mistakes in a repo → [correct](../correct/SKILL.md)
- write or edit a skill, AGENTS.md or CLAUDE.md → [writing-for-agents](../writing-for-agents/SKILL.md)

## Reply

Lead with the answer. Give evidence, material limits and any decision or action the user needs to take. Use plain names for work. Keep process details for requests about the process.

For diagrams outside Viz follow [show-me](../show-me/SKILL.md#choose-the-form). Reserve fenced blocks for code, pseudocode, diffs and commands.
