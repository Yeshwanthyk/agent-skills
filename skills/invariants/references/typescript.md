# TypeScript and Effect

## Property tests

Keep an existing suite's library. For a new suite:

- **Hegel** when bugs hide in edge values or combinations.
- **fast-check** for Effect schemas, controlled schedules, or a cheap function you can run 10,000 times.

Median cases to find a planted list bug, over 100 seeds (Hegel 0.6.11, fast-check 5.0.1):

| Bug | Hegel | fast-check |
| --- | --- | --- |
| A duplicate is dropped | 11 | 320 |
| The smallest int32 breaks | 24 | 420 |
| A list of 15 or more containing 0 breaks | 286 | missed in 10,000 |
| The value 123456 breaks | missed in 10,000 | missed in 10,000 |

A Hegel case costs about ten times more; 100 cases take about 15 ms. Use fuzzing or a proof for a single special value.

A fixed seed tests the same inputs every run. Pin seeds for replay, and let local or scheduled runs vary them.

### Hegel

Install `@hegeldev/hegel` at an exact version: it is in beta and its API still changes. It runs inside Node, Bun or Deno.

```ts
import * as hegel from "@hegeldev/hegel";
import * as gs from "@hegeldev/hegel/generators";

hegel.test((tc) => {
  const xs = tc.draw(gs.arrays(gs.integers({ minValue: -(2 ** 31), maxValue: 2 ** 31 - 1 }), { maxSize: 20 }));
  assert.deepEqual(sort(xs), reference(xs));
}, { testCases: 1000 });
```

Use `hegel.testAsync` for async targets and `hegel.stateful.run` for operation sequences. Replay a failure with the printed `reproduceFailure` blob, then save the shrunk value as an ordinary test. The `ci` profile fixes the seed and turns the example database off.

### fast-check

Check the installed major version. In v5, `fc.assert` always returns a promise: `await` it, or the test ends before the property fails. v5 needs `import * as fc from "fast-check"`, and `fc.property` takes async functions. In v4, use `fc.asyncProperty` for those.

Raise `numRuns` above the default 100 for cheap functions: 10,000 small lists take about 25 ms. Retain the seed and shrink path. Use `fc.commands` to compare operation sequences against an independent model.

For Effect, inspect the lockfile and the matching `@effect/vitest` API before writing tests. Effect v3 uses `Arbitrary.make(schema)` from `effect`; v4 uses `Schema.toArbitrary(schema)` and `FastCheck` from `effect/testing`. Keep package generations aligned. Generated schema values describe the decoded type; encoded representations and invalid inputs need their own generators. Run Effects through the project's test layer or runtime and control time where the property depends on it.

Sources: [Hegel](https://github.com/hegeldev/hegel), [fast-check](https://fast-check.dev/), [configuration](https://fast-check.dev/docs/configuration/), [Effect v3](https://effect.website/docs/v3/schema/arbitrary), [Effect v4](https://effect.website/docs/v4/schema/arbitrary).

## State and races: `tla`

[tla-ts](https://tla-ts.com) model-checks TypeScript itself: top-level `let`s are the state, exported functions are the actions and exported functions returning a boolean are the rules. The npm package and command are both `tla`.

```ts
// credit.tla.ts
let used = false;
let credits = 0;
const reading = [false, false];

export const press = (t: 0 | 1) => {
  if (!used && !reading[t]) reading[t] = true;
};

export const answer = (t: 0 | 1) => {
  if (!reading[t]) return;
  reading[t] = false;
  used = true;
  credits += 1;
};

export const oneCredit = () => credits <= 1;
```

1. Read the matching page from the [docs index](https://tla-ts.com/llms.txt) before writing a model. It is pre-1.0 and its rules change between versions, so pin the version in a project.
2. Import the production functions into `NAME.tla.ts` and keep the state in the model file, so traces name each variable.
3. Split an `async` function into one action per part between its `await`s. A whole one runs as a single step and hides the race. To check whole async functions, pass a directory and stand in for I/O with `request` from `tla-ts:io`.
4. Run `tla NAME.tla.ts -frame` and confirm the actions, parameter values and rules. `number` means -3 to 3. Write boundary values as literal unions.
5. Read the lines above the search. Exit 0 also covers a file with no rules, or one where some exports were skipped. 12 is a broken rule with its trace, 14 a thrown error, and 75 means part or all of the file went unchecked.

`tla NAME.tla.ts --trace run.ndjson` checks states recorded from the real code against the model: 15 names the first step that does not fit. Keep `.tla` specs on [the runner](model-checkers.md), which checks rule coverage and marks the chart.

## Races: fast-check's scheduler

Wrap each async dependency so fast-check decides the order in which calls resolve:

```ts
await fc.assert(fc.property(fc.scheduler(), async (s) => { // v4: fc.asyncProperty
  const db = store();
  const slow = { read: s.scheduleFunction(db.read), write: s.scheduleFunction(db.write) };
  await s.waitFor(Promise.all([credit(slow, 50), credit(slow, 50)]));
  assert.equal(db.balance(), 100);
}), { numRuns: 1000 });
```

A failure prints the order as a `schedulerFor` value. Paste it into a regression test. The scheduler controls only wrapped calls: replace real `fetch`, timers and databases with wrapped versions.

Source: [Scheduler API](https://fast-check.dev/docs/api/interfaces/Scheduler/).

## Fuzz: Jazzer.js

Use Jazzer.js for Node.js coverage-guided fuzzing. Follow the installed package's target signature and CLI, or its Jest integration when the project already uses Jest. TypeScript may need compilation or the documented loader; confirm instrumentation reaches the executed JavaScript, including the implementation module.

Use a byte-oriented target or a structured data provider appropriate to the boundary. Supply seed corpus inputs and explicit libFuzzer run limits through the documented CLI. Confirm async completion and error propagation if the target is asynchronous. Effect applications should isolate the boundary with a test layer or runtime. fast-check and Effect schema generators are not coverage-guided; they do not replace a fuzz target.

Source: [Jazzer.js documentation and examples](https://github.com/CodeIntelligenceTesting/jazzer.js).
