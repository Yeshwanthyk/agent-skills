// Parses a .viz file with the page renderer's own parser, so the CLI and the page share one grammar.
// usage: node parse.cjs check|refs FILE
global.window = {}; global.document = { readyState: 'loading', addEventListener() {} }; global.matchMedia = () => ({ matches: false });
require('../assets/viz.js');
const [mode, file] = process.argv.slice(2);
const d = window.Viz.parse(require('fs').readFileSync(file, 'utf8'));

function report() {
  for (const e of d.errors) console.log(e);
  console.log(d.sections.map((s) => s.kind === 'graph' ? `graph ${s.name} (${s.view}): ${s.nodes.length} nodes, ${s.edges.length} edges, ${s.paths.length} paths, ${s.steps.length} steps${s.cover ? `, cover ${s.cover.rows.length} rows` : ''}` : s.kind === 'tree' ? `tree ${s.name}` : `${s.kind} ${s.name}: ${({ timing: () => `${s.lanes.length} lanes, ${s.marks.length} windows`, gantt: () => `${s.rows.length} rows, ends at ${s.end}${s.cmp ? ` (was ${s.oend})` : ''}${s.crit ? `, ${s.crit.size} on the critical path` : ''}`, causes: () => `${s.fams.length} families, ${s.fams.reduce((a, f) => a + f.causes.length, 0)} causes`, board: () => `${s.cols.length} columns, ${s.cols.reduce((a, c) => a + c.cards.length, 0)} cards`, stock: () => `${s.pts.length} points`, waits: () => `${s.rel.length} holds/waits, ${s.cycles.length} deadlock${s.cycles.length === 1 ? '' : 's'}${s.stuck.length ? `, ${s.stuck.length} stuck` : ''}`, hist: () => `${s.b.length} buckets, ${s.total} samples${s.was ? ', with was' : ''}`, retries: () => `${s.lanes.length} clients, ${s.lanes.reduce((a, l) => a + l.at.length, 0)} attempts${s.policy ? ', with policy' : ''}` })[s.kind]?.() ?? ''}`).join('\n'));
}

function references() {
  const refs = [];
  function collect(o, kind, section, id) {
    for (const ref of [...new Set([o.ref, ...(o.refs || []).map((r) => r[0])].filter(Boolean))])
      refs.push({ kind, section, id, n: o.n, st: o.st, ref, details: Object.values(o.info || {}) });
  }
  for (const s of d.sections) {
    if (s.kind === 'graph') {
      for (const n of s.nodes) collect(n, 'node', s.name, n.id);
      for (const e of s.edges) collect(e, 'edge', s.name, `${e.from} -> ${e.to}`);
    } else if (s.kind === 'tree') {
      const walk = (n) => { collect(n, 'node', s.name, n.label); for (const k of n.kids) walk(k); };
      for (const n of s.root.kids) walk(n);
    }
  }
  console.log(JSON.stringify({ base: d.base, errors: d.errors, refs }));
}

if (mode === 'refs') references(); else report();
process.exitCode = d.errors.length ? 1 : 0;
