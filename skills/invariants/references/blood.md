# Blood

Bind `blood` first and read `blood guide` for syntax. `blood show NAME` prints any signature used here.

## Property tests

A test that takes a seed and a tape generates its input, shrinks failures and prints a replay command:

```blood
test "sort keeps every element" (seed: u64, mut t: std.Tape) {
    let xs = t.vec<i32>(20) { mut t => t.int_span(-9, 9).to_i32() }
    assert sorted(xs) == reference(xs)
}
```

- `blood test` runs eight seeds. Set the budget with `--seeds 1000`.
- Draw from small ranges when equal or neighboring values matter. Uniform `t.draw<i32>()` missed a dropped duplicate in 10,240 trials for each of 100 seeds. The range -9 to 9 found it within the default eight seeds.
- Passing verdicts are cached. Set `BLOOD_NO_VERDICT_CACHE=1` to force a fresh run.
- Use `verify.property(seed: 7, trials: 10000) { mut t => … }` for a fixed budget written in the test.

## Coverage-guided fuzzing

Run the same tape tests with `blood test parser_tests.blood --fuzz 30s`. Check that `corpus=` and `edges=` are above zero in the output. Fuzzing runs on the VM only.

## Races

Run the tasks under `Tasks.Deterministic` and seed the schedule. One seed replays one interleaving:

```blood
test "one credit" (seed: u64) { provide { std.tasks.Tasks.Deterministic } {
    std.tasks.fiber_seed(seed)
    let c = Card { used: std.sync.Atomic.new(0u32), credits: std.sync.Atomic.new(0u32) }
    let _ = all { { redeem(c); 0u32 }, { redeem(c); 0u32 } }
    assert c.credits.load(.SeqCst) == 1
} }
```

Run it with `--engine vm --seeds 200`. Tasks switch only where they yield: put `std.tasks.fiber_yield()` between the read and the write under test. The same bug without a yield passed all 200 seeds. For I/O faults, crashes and time, use the `std.sim` layers.

## Model checking

The `verify` package explores every reachable state of a Blood model, so the model can call the production transition function. Add it with `blood pkg add verify --test`.

1. Derive `Eq, Hash, Copy` on the state.
2. Implement `verify.Model<S, A>`: `init`, `actions`, `step` and `check`. Have `step` call the production function.
3. Explore with `verify.spec<M, S, A>(m).try_explore(.{ name: "card", deadlock: true }).verdict`.
4. Require `.assert_proved()` on the design, and `verify.assert_all_break([verify.breaks("read then write", verdict, .{})])` on a broken variant.

Use `--engine native` for large graphs: 625,256 states took about half a second. The verdict covers the bounds in the model. For user-facing flows with a chart, use [the TLA+ runner](model-checkers.md).
