# Simplicity

**Read when:** adding or reshaping code, choosing an abstraction, or comparing designs.

- Find the nearest peer first (a sibling file, an existing helper, a recent merged PR in the area) and follow it. When the repo has no shared way, say so rather than inventing one.
- Map each new file, table, field and public name to a line in the request.
- Write the caller's usage before the types. Design for observed callers, not guessed ones.
- When a change would distort the design, ask what you would have built had the requirement been there from day one. Redesign as a whole, deliver in steps.
- A new abstraction removes a concrete source of branching, duplication, invalid state or lifecycle risk. Collapse pass-through layers and wrappers with one caller.
- For a replaced API or format, migrate the callers and delete the old path in the same change unless an external contract or stored data still needs it.
- For product scope, ship fewer, polished features. When implementation convenience conflicts with the user's experience, choose the experience.
