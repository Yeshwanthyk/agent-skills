# Go

## Property tests

Use [Rapid](https://pkg.go.dev/pgregory.net/rapid) for a new general-purpose harness. Wrap the property in `rapid.Check`, draw dependent values with `gen.Draw(t, "label")` and bound the run with `-rapid.checks=100`.

Keep [Hegel](https://pkg.go.dev/hegel.dev/go/hegel) in existing suites. Consider adding it for a missing generator after checking the release's Go minimum against `go.mod` and CI. When comparing runners, use the same property, known defect and example budget.

- For local schedules, draw from [`temporal.ZonedDatetimes()`](https://pkg.go.dev/hegel.dev/go/hegel/temporal#ZonedDatetimes). Include explicit offset transitions and check which ones ran. For unique wall times, find the next match by walking UTC instants. Specify the policy for skipped or repeated times separately.
- Start with `hegel.Test` and `hegel.WithTestCases(100)`. Replay a failure with `hegel.WithReplay(blob)` when available. Save the shrunk input as a Go regression test because the [example database](https://pkg.go.dev/hegel.dev/go/hegel#WithDatabase) defaults off in CI.

## Coverage-guided fuzzing

For parsers and codecs, seed a [Go fuzz test](https://go.dev/doc/security/fuzz/) with `f.Add` and call the real decoder inside `f.Fuzz`. Run one package and target, for example `go test -run='^$' -fuzz='^FuzzDecode$' -fuzztime=30s ./codec`. Replay saved failures with ordinary `go test ./codec`.
