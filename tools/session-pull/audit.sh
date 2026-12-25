#!/usr/bin/env bash
# Report how recent Claude Code and pi sessions picked up the skills in this repo.
# usage: tools/session-pull/audit.sh [--days N] [--json] [--claude DIR] [--pi DIR]
# Skips subagent, T3 title and skilltest sessions. Reads made inside pi codemode scripts are
# not recorded in transcripts, so they are not counted.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
days=7 claude=$HOME/.claude/projects pi=$HOME/.pi/agent/sessions json=()
while [ $# -gt 0 ]; do
  case $1 in
    --days) days=$2; shift 2 ;;
    --claude) claude=$2; shift 2 ;;
    --pi) pi=$2; shift 2 ;;
    --json) json=(--json); shift ;;
    *) sed -n '2,5s/^# //p' "$0" >&2; exit 2 ;;
  esac
done
export PATH="$HOME/.blood/bin:$PATH"
mkdir -p "$here/build"
(cd "$here" && blood build session_pull.audit.main -o build/audit >&2)

list() {
  [ ! -d "$2" ] || find "$2" -name '*.jsonl' -mmin "-$((days * 1440))" -not -path '*/subagents/*' \
    -not -path '*skilltest*' -not -path '*t3code-claude-title*' | sed "s/^/$1	/"
}
{ list claude "$claude"; list pi "$pi"; } | "$here/build/audit" ${json[@]+"${json[@]}"}
