---
name: unslop
description: "Trim jargon and filler in prose, docs, PRs and commits. Use plain mode on request."
disable-model-invocation: true
---

# Unslop

## Plain mode (explicit request)

“Bro” or a request to talk plain switches later replies to conversational English until the user ends it. Give the answer, reason and any next action. Define necessary terms once. A request to edit one text applies only to that text.

## Process

Preserve the author's voice, facts, warnings and conditions. Carry code blocks, commands, paths, flags and quoted errors over character for character. Leave good sentences alone.

## Slop patterns

- Replace general claims with the actor, mechanism and effect. “The compiler rejects unknown fields” tells the reader where validation happens.
- Name sources and label uncertainty. Replace unsupported intensity with evidence or cut the claim.
- Use one name per concept. Keep exact code symbols. Replace internal IDs and project shorthand with names the reader knows.
- Drop announcements, rhetorical contrasts, filler, repeated conclusions and labels that restate their sentence. Use everyday verbs.
- Split sentences that force a second reading. Restore missing articles and verbs. Keep conditions beside their consequences and “only” beside what it limits.
- Use sentence case, straight quotes and restrained emphasis. Prefer periods and commas to em dashes, semicolons and connector colons. Follow product conventions for UI copy.

## Technical writing

Choose the document's purpose. A tutorial walks through visible results. A how-to puts the common task first and branches on conditions. Reference mirrors the system's structure and covers options, limits and errors. Explanation connects a decision to its consequences. Link out when the purpose changes.

Address the reader directly. Put conditions before commands. Number ordered steps, mark UI controls in bold and code in backticks. Use descriptive links. Keep PR descriptions readable in under a minute and link bulky logs and tables. Give the command behind counts and tree claims.

## Completion

Read once for meaning. Check every negation, qualifier, count and evidence gap against the source. Return the revised text unless the user asked for a critique.
