---
name: viz
description: "Render interactive flows, sequences, statecharts, call trees, diffs and charts from compact .viz data."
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

Use `view: seq` for ordered messages or `view: states` for lifecycles under the graph heading. For unfamiliar syntax, run `python3 <viz>/scripts/viz.py example VIEW` for just one example:

- Graphs: `flow`, `seq`, `states`, `ranked` (columns), `stack`, `sankey` (volume).
- Charts: `timing` (overlap), `gantt` (critical path), `hist`, `retries`, `stock` (levels), `waits` (locks), `causes`, `board`.
- Calls: `tree`, `diff`. Redirect `viz.py calltree --entry NAME` or `viz.py calldiff BASE HEAD --max-depth 4 PATH` into the file.

For drawing walkthroughs, coverage or advanced layouts, read just the matching [grammar](references/grammar.md) section. For extra [chart options](references/charts.md), look up the chart by name.

## Show it

`viz.py` below means `python3 <viz>/scripts/viz.py`. Keep renderer code, generated HTML and raw traces out of model context. Redirect large outputs to files.

- **T3** with `html_render`: send this wrapper with the data to `html_preview`, inspect the result, then reuse it in `html_render`. If the CDN fails, use the local page.
  ```html
  <script src="https://cdn.jsdelivr.net/gh/Yeshwanthyk/agent-skills@ae0dcfc76376bca3cd7370863f142818e928b9df/skills/viz/assets/viz.js"></script>
  <script type="text/viz">…</script>
  ```
- **Local**: save once to `/tmp/viz/NAME.viz`. In Rex with rexer, run `rexer viz FILE.viz` ([controls](references/terminal.md)). Otherwise `viz.py html FILE.viz --open` checks and opens the standalone page. In pi prefer glimpse when available. Report the path.
- **Export**: `viz.py png FILE.viz -o FILE.png` for one section. For a self-contained page, add `text/viz` blocks and a final `<script data-viz></script>`, then run `viz.py inline PAGE.html`.

## Completion

Fix parse errors. Use `viz.py check --refs FILE.viz` for code citations. Inspect the actual view or screenshot and disclose any gap. Let the visual carry the structure. Add only the takeaway and material limits.
