#!/usr/bin/env bash
# Read-only preflight for eval runs. Usage: doctor.sh [harness]   (claude | pi; default claude)
set -u
harness="${1:-claude}"
repo="$(cd "$(dirname "$0")/../../../.." && pwd)"
fail=0
check() { if eval "$2" >/dev/null 2>&1; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }

check "blood on PATH or in ~/.blood" "PATH=\$PATH:\$HOME/.blood/bin blood --version"
check "$harness CLI on PATH" "command -v $harness"
check "$harness CLI runs" "$harness --version"
check "git repo at $repo" "git -C '$repo' rev-parse --git-dir"
check "fixture setup scripts present" "ls '$repo'/eval/fixtures/*/setup.sh"
if lint="$("$repo/scripts/skills" eval lint 2>&1)"; then echo "ok   lint: ${lint##*$'\n'}"
else echo "FAIL lint:"; grep -v '^warn' <<<"$lint"; fail=1; fi
# Runs test the working tree, but real sessions load the gitgud install; a fix that never reached the lock never ran.
lock="${GITGUD_LOCK:-$HOME/.gitgud/gitgud.lock.json}"
last="$(git -C "$repo" log -1 --format=%H HEAD -- skills)"
installed="$(jq -r 'first(.sources[] | select((.repo // "") | endswith("/agent-skills")) | .resolvedCommit)' "$lock" 2>/dev/null)"
if [ -z "$installed" ]; then echo "warn install: no agent-skills source in $lock"
elif git -C "$repo" merge-base --is-ancestor "$last" "$installed" 2>/dev/null; then echo "ok   install: ${installed:0:7} includes the last skills/ commit ${last:0:7}"
else echo "warn install: ${installed:0:7} predates skills/ commit ${last:0:7}; push, then gitgud update --global && gitgud apply --global from outside the repo"; fi
stale="$(find "${TMPDIR:-/tmp}" -maxdepth 1 -name 'skilleval-*' -mmin +120 2>/dev/null | wc -l | tr -d ' ')"
[ "$stale" -gt 0 ] && echo "warn $stale eval workspace(s) older than 2h in ${TMPDIR:-/tmp} (left by killed runs; remove them if no run is live)"
echo "skills dirty: $(git -C "$repo" status --porcelain -- skills | wc -l | tr -d ' ') path(s) (runs test the working tree)"
exit $fail
