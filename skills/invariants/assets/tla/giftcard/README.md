# Gift card, two tabs

Two tabs try to redeem the same gift card. The buggy model reads the balance and awards credit in separate steps.

```sh
python3 ../../../scripts/tla_chart.py run GiftCard.tla --require-rule NoDoubleCredit --viz chart.viz --fix GiftCardFixed.cfg
```

Both tabs press before either receives an answer. The second answer breaks `NoDoubleCredit`. The fix checks the current card while awarding credit. In `chart.checked.viz`, `redeem` and `reuse` work and `twotabs` is fixed. The model omits network failures, so `checking -> offline` and the `dropped` story remain uncovered.

## Unified Spock + EveryState pipeline

Run from this directory. Omit `--spock-prove any_tabs` if Z3 is unavailable and report only the finite check.

```sh
python3 ../../../scripts/tla_chart.py pipeline GiftCard.tla \
  --spock GiftCard.spock --spock-model buggy --spock-fix fixed --spock-prove any_tabs \
  --require-rule NoDoubleCredit --viz chart.viz --fix GiftCardFixed.cfg \
  --fields credits \
  --trace double-credit.jsonl --good-trace single-credit.jsonl \
  --require-actions press,answer --require-fields credits
```

[GiftCard.spock](GiftCard.spock) uses `terminal` where TLA+ uses `Done`. Both finite models must expose the same double credit and reject it after the fix. The separate `any_tabs` proof uses the relation between card usage and credits to prove safety for any tab count.

## Check the Spock verdict

```sh
sp=$(python3 ../../../scripts/tla_chart.py engine --spock)
"$sp" check GiftCard.spock --model buggy                  # exit 0, expected violation
"$sp" check GiftCard.spock --model buggy --ignore-expect  # exit 12, actual violation
"$sp" check GiftCard.spock --model fixed --ignore-expect  # exit 0, invariant holds
```

The fixed model rejects the double-credit log at line 5 and accepts the single-credit log. Both logs are fixtures. For application evidence, replay the actions through the real checkout and record the reads and writes.

## Replay Spock's counterexample in EveryState

Run the standalone bridge command from this directory to export Spock's shortest counterexample, convert it to EveryState JSONL, and replay it against both TLA+ configs (pass `-o trace.jsonl` to keep the converted file):

```sh
python3 ../../../scripts/tla_chart.py bridge GiftCard.spock GiftCard.tla \
  --model buggy --fix GiftCardFixed.cfg --fields credits
```

The buggy TLA+ model follows the trace and reports `NoDoubleCredit` at line 5 (exit 12). The fixed model rejects that line because `Answer(t2)` leaves one credit and the trace reports two (exit 20). This checks the exported execution and its credit observations across both models.
