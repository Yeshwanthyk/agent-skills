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
