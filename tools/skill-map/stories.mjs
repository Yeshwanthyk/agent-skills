// Routes through the collection, played on the map. Each step lights `doc` and draws a wire from `from`
// (default: the previous step). build.mjs fails a step whose two docs share no link, so a story that
// goes stale after an edit shows up in the build output and on the page.
const R = 'skills/yesh-router/';
export const STORIES = [
  {
    id: 'crash', name: 'crash report → diagnose',
    steps: [
      { doc: `${R}SKILL.md`, caption: 'The host sends the router every turn. A new task is matched against the <em>triggers</em> first.' },
      { doc: `${R}SKILL.md#triggers`, caption: 'The trigger line "bug / failing / crash / stuck job / 500" picks <em>diagnose</em>; the reply opens with its Method line.' },
      { doc: 'skills/diagnose/SKILL.md', caption: 'diagnose runs a red-to-green loop. It calls how for the path and its History view for regressions.' },
      { doc: 'skills/diagnose/references/trace-forensics.md', caption: 'Only a supplied trace or profile opens <em>trace-forensics</em>. A plain failing test never loads it.' },
    ],
  },
  {
    id: 'slow', name: 'slow endpoint → hillclimb playbook',
    steps: [
      { doc: `${R}SKILL.md`, caption: 'The router matches the new task against its triggers.' },
      { doc: `${R}SKILL.md#triggers`, caption: '"perf / slow / regression" picks the <em>hillclimb</em> playbook, for one fix or a long climb.' },
      { doc: `${R}playbooks/hillclimb.md`, caption: 'A playbook is a procedure inside the router. It borrows skills rather than repeating them.' },
      { doc: 'skills/benchmark-checklist/SKILL.md', caption: 'Step 1 vets every number with <em>benchmark-checklist</em>.' },
      { doc: `${R}references/principles/state-ownership.md`, from: `${R}playbooks/hillclimb.md`, caption: 'A fix that adds concurrency needs an owner, so that step links <em>state-ownership</em>.' },
    ],
  },
  {
    id: 'pr', name: 'any PR → show-me visual outline',
    steps: [
      { doc: `${R}SKILL.md`, caption: 'The router has one fixed rule: every PR description takes the <em>visual route</em>.' },
      { doc: `${R}SKILL.md#triggers`, caption: 'The rule sits at the top of the router\'s <em>triggers</em>, above every method row.' },
      { doc: 'skills/show-me/SKILL.md', caption: 'The rule names show-me\'s workflow; <em>show-me</em> owns it, whatever method is active.' },
      { doc: 'skills/show-me/references/visual-pr.md', caption: 'show-me follows its <em>visual-pr</em> workflow. The installed pr skill is not on this route: nothing links to it.' },
    ],
  },
  {
    id: 'edit', name: 'edit a skill → writing-for-agents',
    steps: [
      { doc: `${R}SKILL.md`, caption: 'The router matches the new task against its triggers.' },
      { doc: `${R}SKILL.md#triggers`, caption: 'The trigger line "skill / AGENTS.md / CLAUDE.md edit" links <em>writing-for-agents</em>.' },
      { doc: 'skills/writing-for-agents/SKILL.md', caption: 'It sets the rules for pointers, the information hierarchy, and completion criteria.' },
      { doc: 'skills/writing-for-agents/SKILL-MECHANICS.md', caption: 'For a skill, it adds frontmatter, the invocation choice, and how a router reaches hidden skills.' },
    ],
  },
];
