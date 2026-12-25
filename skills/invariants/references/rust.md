# Rust

## Property: proptest

Keep proptest where it already covers the contract. For a new suite where bugs hide in edge values or combinations, use [Hegel](#property-hegel).

Compose strategies with `proptest!` or a configured TestRunner. Prefer dependent strategies over rejection filters. Set an explicit case count and report limits that prevent meaningful exploration.

For sequences, generate a Vec of domain operations and execute each against both the real implementation and a small independent model. Normal sequential tests do not explore thread schedules. Retain proptest regression persistence files according to project policy and add concrete regression tests for important failures. Persisted seeds may depend on generator and framework versions; record the minimized values as well.

Sources: [proptest guide](https://proptest-rs.github.io/proptest/), [API](https://docs.rs/proptest/latest/proptest/).

## Property: Hegel

Add `hegeltest` as a dev dependency at an exact version: it is in beta and its API still changes.

```rust
use hegel::{TestCase, generators as gs};

#[hegel::test(test_cases = 1000)]
fn keeps_every_element(tc: TestCase) {
    let xs: Vec<i32> = tc.draw(gs::vecs(gs::integers::<i32>()).max_size(20));
    assert_eq!(sort(&xs), reference(&xs));
}
```

In TypeScript it [found planted bugs in far fewer cases](typescript.md#property-tests); that comparison has not been run in Rust. A case costs about ten times more than proptest's: 63 ms against 6.4 ms for 10,000 small lists. Replay with the printed `reproduce_failure` blob and save the shrunk value as an ordinary test.

Sources: [Hegel](https://github.com/hegeldev/hegel), [API](https://docs.rs/hegeltest).

## Property: ephyra

Choose [ephyra](https://github.com/datadog-labs/ephyra) for a new Rust harness when no runner exists yet and the campaign needs coverage reach on stable without cargo-fuzz, or several distinct failures from one long run. It is pre-1.0 with an unfrozen API: pin the exact version and check the installed docs before using an API.

Mark each generator and its domain predicate with `#[ephyra::generator]`, attach shrinkers (`with_shrink`, `derive(Arbitrary)`), and count a run only after `ephyra check` passes; that is the step 3 generator check. Set `.len(..)` explicitly, since the default size stays small. Use the `coverage` feature with `EPHYRA_COVERAGE_FILTER=<crate under test>` to find unreached code, `EPHYRA_FAILURES=n` with `ephyra::signature(..)` for multi-failure runs, and keep the printed `EPHYRA_REPLAY` line plus the shrunk value as the regression. It has no per-test timeout or process isolation: run code that can hang, abort, or overflow the stack in a child process.

Sources: [README](https://github.com/datadog-labs/ephyra), [STARTUP.md](https://github.com/datadog-labs/ephyra/blob/main/STARTUP.md), [API.md](https://github.com/datadog-labs/ephyra/blob/main/API.md) (including "Things that do not exist").

## Races: shuttle and loom

Ordinary threads rarely hit the bad order: 1,000 plain runs passed a lost update that both tools caught. Pick by size:

- **[loom](https://docs.rs/loom)** tries every order. Use it for a small lock-free structure with two or three threads. Bound a large search with `LOOM_MAX_PREEMPTIONS` and report the bound.
- **[shuttle](https://github.com/awslabs/shuttle)** samples random orders. Use it for larger code. A pass is evidence, not proof.

Both replace the standard library's primitives, so route the code under test through one module:

```rust
#[cfg(loom)] pub use loom::{sync, thread};
#[cfg(feature = "shuttle")] pub use shuttle::{sync, thread};
#[cfg(not(any(loom, feature = "shuttle")))] pub use std::{sync, thread};
```

- loom: wrap the test body in `loom::model(|| …)`; run `RUSTFLAGS="--cfg loom" cargo test --release`.
- shuttle: wrap it in `shuttle::check_random(|| …, 1000)`, or `check_pct(|| …, 1000, 3)` for bugs that need a few specific switches. Replay the printed schedule with `shuttle::replay`.

## Fuzz: cargo-fuzz

Use cargo-fuzz and libFuzzer. Inspect `cargo fuzz --help` and the selected subcommand before choosing flags. Confirm nightly toolchain and platform support. Add a target to the existing fuzz crate; initialize one only when the project lacks it.

Use `libfuzzer_sys::fuzz_target!` with bytes, or an `arbitrary::Arbitrary` input for structured exploration. Assert semantic invariants where a panic-free parser could still return wrong results. Keep production code instrumented and document the sanitizer and build configuration.

Use bounded `cargo fuzz run` campaigns, `tmin` for failing-input minimization, and `cmin` for corpus reduction according to the installed CLI. Replay the failure artifact and retain it alongside the target or as a normal Cargo regression test. Coverage reports are meaningful only for the instrumented build exercised.

Sources: [Rust Fuzz Book](https://rust-fuzz.github.io/book/), [cargo-fuzz](https://github.com/rust-fuzz/cargo-fuzz).
