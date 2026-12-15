---
name: reframe
description: "Find the expert terms for what you're building and rewrite your description with verified examples."
disable-model-invocation: true
metadata:
  credits: "Adapted from Lauren Tan's pstack, https://github.com/cursor/plugins/tree/main/pstack/skills/reframe, MIT (see LICENSE)"
---

# Reframe

## Identify the problem

Start with the user's words and the files or examples they point to. If several problems fit, give the two or three likeliest names and an observable sign that distinguishes each. Pick the best fit and cite the detail that decided it.

## Name the concepts

Rank terms by which decisions they change. Aim for 8–12 when the evidence supports them. For each, connect the user's phrase to a plain definition, a real system or paper using the term, and a request the user can now make precisely. Open each source and link the passage that confirms that meaning. Drop unsupported terms.

Look across two or three neighboring fields. For each useful analogy, say what transfers and where it breaks. Flag a missing constraint if it would change the design.

## Rewrite

End with a standalone rewrite in the user's voice. Keep the original goal and constraints, use only terms that clarify the request, and leave unresolved choices open. Stop at the rewrite unless the user also asked for implementation.
