---
name: viz
description: "Render interactive flows, sequences, statecharts, call trees, diffs and charts from compact .viz data."
disable-model-invocation: true
---

# Viz

## Pick the view

Write the smallest `.viz` that answers the question. Reuse an existing file when possible. For a basic flow this is the complete syntax:

```text
== graph Save
edit: Editor @edit.ts:4
save: Save @store.ts:8
done: Saved
!err: Rejected
ok: edit > save => done
!fail: edit > save =| err
```

Paths create edges. Add `a -> b: payload` only for labels or message order, `~>` for async. Append `| payload | narration` to a path for replay. Use one graph with named paths for related stories. Prefix changes with `+` or `-`. Cite code with `@path:line`, ground numbers in measurements and mark uncertain items `?`.

Use `view: seq` for ordered messages or `view: states` for lifecycles under the graph heading. For unfamiliar syntax, run `<viz>/scripts/viz example VIEW` for just one example:

- Graphs: `flow` (above), `seq`, `states`, `ranked` (columns), `stack`, `sankey` (volume).
- Charts: `timing` (overlap), `gantt` (critical path), `hist`, `retries`, `stock` (levels), `waits` (locks), `causes`, `board`.
- Calls: `tree`, `diff`. Redirect `viz calltree --entry NAME` or `viz calldiff BASE HEAD --max-depth 4 PATH` into the file.

For drawing walkthroughs, coverage, layouts or chart options, run `viz help TOPIC` (`viz help` lists them). It prints just that part of the [grammar](references/grammar.md) and [charts](references/charts.md).

## Show it

`viz` below means `<viz>/scripts/viz` (`viz --help` lists every command). Every command takes a file, or `-` for stdin, which it saves to `/tmp/viz/TITLE.viz`. To change a diagram, edit the lines in that file and rerun. Keep renderer code, generated HTML and raw traces out of model context.

- **T3** with `html_render`: `viz page FILE.viz` prints the path of a ready page, its height, and any overlap, clipped text or sideways scrolling it found. Fix those, then pass the path and height to `html_render`. The page is already measured, so use `html_preview` only when it says `not measured` or the layout is new to you.
- **Local**: in Rex with rexer, run `rexer viz FILE.viz` ([controls](references/terminal.md)). Otherwise `viz html FILE.viz --open` checks and opens the standalone page. In pi prefer glimpse when available. Report the path.
- **Export**: `viz png FILE.viz -o FILE.png` for one section. For a self-contained page, add `text/viz` blocks and a final `<script data-viz></script>`, then run `viz inline PAGE.html`.

## Completion

Fix parse errors. Use `viz check --refs FILE.viz` for code citations. For local and exported views, inspect the result. Disclose any gap. Let the visual carry the structure. Add only the takeaway and material limits.
