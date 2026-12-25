#!/usr/bin/env bash
# Digest recent Claude Code and Codex sessions into OUT, with local identity removed.
# usage: tools/session-pull/pull.sh [DAYS] [OUT]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
days=${1:-30}
out=${2:-$here/build/digests}
export PATH="$HOME/.blood/bin:$PATH"

if [ -e "$out" ] && [ ! -f "$out/index.tsv" ]; then
  echo "$out exists and is not a digest directory" >&2
  exit 1
fi
mkdir -p "$here/build"
(cd "$here" && blood build -o build/session-pull >&2)
[ ! -f "$out/index.tsv" ] || find "$out" -maxdepth 1 -name '*.txt' -delete

roots=()
for r in "$HOME/.claude/projects" "$HOME/.codex/sessions" "$HOME/.codex/archived_sessions"; do
  [ ! -d "$r" ] || roots+=("$r")
done
find "${roots[@]}" -name '*.jsonl' -mmin "-$((days * 1440))" -not -path '*/subagents/*' | "$here/build/session-pull" "$out"

login=$(git config --global user.name || true)
find "$out" -maxdepth 1 -type f -print0 | HOME_DIR=$HOME LOGIN=$login ACCOUNT=$(id -un) xargs -0 perl -pi -e '
  s/\Q$ENV{HOME_DIR}\E/~/g;
  s{/Users/\w*}{~}g;
  s/\b[\w-]+\.tail[0-9a-f]+\.ts\.net/TAILNET_HOST/g;
  s/\b100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d+\.\d+\b/TAILNET_IP/g;
  s/Users-\Q$ENV{ACCOUNT}\E/home/g;
  s/\Q$ENV{LOGIN}\E/USER/gi if length $ENV{LOGIN};
  s/\b\Q$ENV{ACCOUNT}\E(?!-)\w*/USER/gi;
'
echo "$out: $(($(wc -l < "$out/index.tsv") - 1)) sessions"
