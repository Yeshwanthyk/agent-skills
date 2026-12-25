#!/usr/bin/env bash
# Time `cowt seed` on a real repo: median and range over N runs, cowt builds alternated run by run.
# Usage: bench-seed.sh REPO RUNS BIN [BIN...]
# Each run adds a throwaway worktree (trigger skipped), times `cowt seed` with hooks off, checks the
# seed cloned something and exited 0, then deletes the worktree and its branch outside the timed region.
# Prints one row per run (build, seconds, exit code, cloned) and a summary per BIN.
set -u
[ $# -ge 3 ] || { echo "usage: bench-seed.sh REPO RUNS BIN [BIN...]" >&2; exit 2; }
repo=$1 runs=$2; shift 2
scratch=$(mktemp -d "${TMPDIR:-/tmp}/bench-seed-XXXXXX")
rows="$scratch/rows.tsv"; : >"$rows"
cleanup() { rm -rf "$scratch"; git -C "$repo" worktree prune; }
trap cleanup EXIT
trap 'exit 130' INT TERM
export COWT_NO_HOOKS=1 TIMEFORMAT=%3R
for bin; do "$bin" help >/dev/null 2>&1; done # build before timing

for ((i = 0; i < runs; i++)); do
  for bin; do
    b="bench-seed-$$-$i"; wt="$scratch/$b"
    COWT_SKIP_HOOK=1 git -c core.fsmonitor=false -C "$repo" worktree add -q -b "$b" "$wt" HEAD 2>/dev/null
    secs=$({ time "$bin" seed "$wt" >"$scratch/seed.log" 2>&1; echo $? >"$scratch/rc"; } 2>&1)
    n=$(sed -n 's/.*seeded .* (\([0-9]*\) cloned).*/\1/p' "$scratch/seed.log")
    printf '%s\t%s\t%s\t%s\n' "$bin" "$secs" "$(cat "$scratch/rc")" "${n:-0}" | tee -a "$rows"
    rm -rf "$wt"; git -C "$repo" worktree prune; git -C "$repo" branch -qD "$b" 2>/dev/null
  done
done

for bin; do
  awk -F'\t' -v b="$bin" '$1 == b' "$rows" | sort -t$'\t' -k2,2n | awk -F'\t' '
    { t[NR] = $2; if ($3 != 0 || $4 == 0) bad++; cloned = $4 }
    END { m = NR % 2 ? t[(NR + 1) / 2] : (t[NR / 2] + t[NR / 2 + 1]) / 2
      printf "SUMMARY\t%s\tmedian=%.3fs\tmin=%s\tmax=%s\truns=%d\terrors=%d\tcloned=%s\n", $1, m, t[1], t[NR], NR, bad, cloned }'
done
