# Gift card, two tabs

An invented example of the statechart → model check → marked statechart path. One gift card is redeemed from two browser tabs. The current code reads the card, awaits, then writes, so both tabs can credit it. The fix writes conditionally, re-checking the card in the same step.

```sh
python3 ../../../scripts/tla_chart.py run GiftCard.tla --require-rule NoDoubleCredit --viz chart.viz --fix GiftCardFixed.cfg
```

Expected: the current model breaks `NoDoubleCredit` in 4 steps (t1 Press, t2 Press, t1 Answer, t2 Answer, the same on every run), deadlock holds because `Done` lets finished tabs stand still, and the fixed model is clean. In `chart.checked.viz`, `redeem` and `reuse` work, `twotabs` is fixed, a `!` path ends at "The card paid out twice", and `dropped` is unreached. The script also reports `checking -> offline` as an arrow the model never takes: the model has no network failure, which is a gap to close or to state in the hand-off.

## Unified Spock + EveryState pipeline

Run the entire workflow in one command from this directory. `tla_chart.py` caches both pinned engines (`spock 0.13.0` and `everystate 0.4.1`) once; only `--spock-prove any_tabs` requires `z3` on `PATH`.

```sh
python3 ../../../scripts/tla_chart.py pipeline GiftCard.tla \
  --spock GiftCard.spock --spock-model buggy --spock-fix fixed --spock-prove any_tabs \
  --require-rule NoDoubleCredit --viz chart.viz --fix GiftCardFixed.cfg \
  --fields credits \
  --trace double-credit.jsonl --good-trace single-credit.jsonl \
  --require-actions press,answer --require-fields credits
```

This runs five stages in sequence and exits 0 only when every gate passes:
1. **Spock check**: checks `buggy` (finds the 4-step double credit) and `fixed` (14 distinct states, clean).
2. **Spock prove**: proves `no_double_credit` for any number of tabs via Z3 (`any_tabs`, 10/10 obligations).
3. **Spock → EveryState bridge**: converts Spock's counterexample trace into EveryState JSONL (`State::press` → `Press`, `State::answer` → `Answer`, `args` → `params`, observed `credits`) and replays it in `everystate conform` against `GiftCard.cfg` (reproduces `NoDoubleCredit`, exit 12) and `GiftCardFixed.cfg` (rejects line 5, exit 20).
4. **EveryState check + statechart**: checks `GiftCard.tla` (`GiftCard.cfg` and `GiftCardFixed.cfg`) and writes `chart.checked.viz`.
5. **Recorded trace conformance**: verifies `double-credit.jsonl` and `single-credit.jsonl` against both Spock (`spock trace` with action/field coverage gates) and EveryState (`everystate conform`).

## Repeat the check in Spock

Run these commands from this directory with [Spock 0.13.0](https://github.com/leostera/spock/releases/tag/v0.13.0) and Z3 on `PATH`. Only the proof and the `any_tabs` model in `spock test` need Z3.

1. **Port the model.** [GiftCard.spock](GiftCard.spock) maps the TLA+ variables to a typed `State`, `Init` and `Next` to actions, and the two `.cfg` files to named models. Spock uses a `terminal` predicate where TLA+ uses the `Done` action to allow finished tabs to stop.
2. **Check two tabs.** The `buggy` model lets each tab use its earlier read. The shortest counterexample takes four actions after initialization: both tabs press, then both answers award a credit. The `fixed` model checks the current card when awarding credit. It explores 14 distinct states and passes, matching the fixed EveryState verdict.
3. **Prove safety for any tab count.** `any_tabs` leaves `Tab` unbound. Z3 checks that an unused card has zero credits and a used card has exactly one, that every action preserves this relation, and that it implies `no_double_credit`.
4. **Check the same scenario as an observed run.** These sample logs record the action, tab, and observed credit total when it changes or when an answer completes. The double-credit log is legal in the buggy transition model and violates its invariant (exit 12). The fixed model rejects it at line 5 (exit 14) and accepts the single-credit log (exit 0). The coverage flags require both business actions and an observation of `credits`.

```sh
spock check GiftCard.spock --model buggy  # expected exit 12
spock check GiftCard.spock --model fixed
spock prove GiftCard.spock --model any_tabs
spock trace GiftCard.spock double-credit.jsonl --model buggy  # expected exit 12
spock trace GiftCard.spock double-credit.jsonl --model fixed \
  --require-actions press,answer --require-fields credits  # expected exit 14
spock trace GiftCard.spock single-credit.jsonl --model fixed \
  --require-actions press,answer --require-fields credits
spock test GiftCard.spock  # expects the buggy check to fail
```

The JSONL files are fixtures for the invented example. For a real checkout, replay the four actions through the application, collect the log at the read and write boundaries, and save the replay as a regression test. The inductive proof covers the model's safety invariant. The fixture checks compare the observations each file supplies.

## Replay Spock's counterexample in EveryState

Run the standalone bridge command from this directory to export Spock's shortest counterexample, convert it to EveryState JSONL, and replay it against both TLA+ configs (pass `-o trace.jsonl` to keep the converted file):

```sh
python3 ../../../scripts/tla_chart.py bridge GiftCard.spock GiftCard.tla \
  --model buggy --fix GiftCardFixed.cfg --fields credits
```

The buggy TLA+ model follows the trace and reports `NoDoubleCredit` at line 5 (exit 12). The fixed model rejects that line because `Answer(t2)` leaves one credit and the trace reports two (exit 20). This checks the exported execution and its credit observations across both models.
