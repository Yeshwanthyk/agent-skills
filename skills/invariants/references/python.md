# Python

## Property: Hypothesis

Use Hypothesis with the project's runner. Compose strategies under `@given`; set an appropriate `max_examples` through project profiles or `@settings`. Keep fixture state isolated per generated example: a test-runner fixture does not reset between Hypothesis calls.

Use `RuleBasedStateMachine` for generated action sequences and invariants. Build constraints into strategies where practical; investigate excessive filtering or deadline failures before disabling health checks. Preserve the example database according to project conventions and promote important failures to explicit `@example` cases or ordinary regression tests. Record the reproduction blob and version when available; concrete regression inputs survive framework upgrades more reliably.

Sources: [Hypothesis](https://hypothesis.readthedocs.io/en/latest/), [stateful testing](https://hypothesis.readthedocs.io/en/latest/stateful.html).

## Races and state: `harrow verify`

`harrow verify` explores every state of a small Python model, including orders across `await`, without running it. Module variables are the state, functions are the actions and `invariant_*` functions are the rules:

```python
used = False
credits = 0
reading = [False, False]

def press(t: bool):
    global reading
    if not used and not reading[int(t)]:
        reading[int(t)] = True

def answer(t: bool):
    global used, credits
    if reading[int(t)]:
        reading[int(t)] = False
        used = True
        credits = credits + 1

def invariant_one_credit():
    return credits <= 1
```

1. Confirm `harrow verify --help` works. The PyPI release lacks the command, and some 0.4.2 builds do too. Install from main with `uv tool install --force git+https://github.com/Yeshwanthyk/harrow@main`.
2. Name the file `*.tla.py` to import local production functions, so the check covers the real code.
3. Run `harrow verify MODEL --frame` and confirm the state, actions and parameter values are the ones you meant.
4. Run `harrow verify MODEL --format text`. Exit 0 means every reachable state passed, 1 is a violation with its trace, and 2 means unfinished.

Annotate every action parameter or give its values in the TOML companion. Use the companion for deadlock, fairness and progress rules. Add `--everystate PATH` or `--spock PATH` to require the same verdict from a second checker; take the paths from `tla-chart engine --all`. `--export-tla DIR` hands the model to [EveryState](model-checkers.md). Harrow's `docs/verify.md` lists the supported Python.

## Fuzz: Atheris

Use Atheris. Instrument target imports with `atheris.instrument_imports()` and functions where needed; follow the installed version's `Setup`/`Fuzz` interface. A target normally receives bytes and may use `FuzzedDataProvider` for structured arguments.

Catch expected decode and validation errors only. Confirm the target receives coverage feedback. Complex formats can benefit from a custom mutator; native extension coverage and sanitizers require a compatible instrumented build. Check platform and Python support before installing or rebuilding dependencies.

Use explicit libFuzzer run limits and an artifact location. Replay a saved artifact through the same target, then minimize and retain it. Keep a deterministic regression test even when the fuzzing toolchain is unavailable in ordinary CI.

Source: [Atheris documentation](https://github.com/google/atheris).
