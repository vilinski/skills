#!/bin/bash
# Shared helpers of the agterm-orchestrator scripts. Source this file; do not run it.
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }
for tool in git agtermctl jq; do
  command -v "$tool" >/dev/null 2>&1 || die "$tool is not on PATH"
done
[ -n "${AGTERM_SESSION_ID:-}" ] || die "run this inside an agterm session (AGTERM_SESSION_ID is empty)"

common=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || die "run this inside a git repository"
ROOT=$(dirname "$common")                      # the main checkout
STATE="$common/agterm-orchestrator"            # briefs, launchers, tasks, state.md; never committed
WT="$ROOT/.worktrees"                          # one worktree per worker
PREFIX="${AGTERM_ORCH_BRANCH_PREFIX:-feat/}"
ORCH="$AGTERM_SESSION_ID"                      # the orchestrator: the session that runs the script
mkdir -p "$STATE/briefs" "$STATE/run" "$STATE/tasks"

# Keep the worktrees out of git status of the main checkout.
exclude="$common/info/exclude"
grep -qxF '/.worktrees/' "$exclude" 2>/dev/null || { mkdir -p "$common/info"; echo '/.worktrees/' >> "$exclude"; }

base_ref() { git -C "$ROOT" symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null || echo origin/main; }

# The workers are the companions of the orchestrator session.
workers_json() {
  agtermctl tree --json | jq --arg p "$ORCH" '[.result.tree.workspaces[].sessions[] | select(.parent == $p) | {id, name, cwd}]'
}
worker_id() {
  workers_json | jq -r --arg n "$1" '[.[] | select(.name == $n) | .id] | if length == 1 then .[0] else empty end'
}

# Single-quote a value for /bin/sh.
sq() { printf "'%s'" "$(printf '%s' "$1" | sed "s/'/'\\\\''/g")"; }

# Write the start script of a session and print its path.
# The session gets the PATH of the orchestrator, so it finds the same tools.
write_launcher() { # <name> <agent> <prompt-file>
  local bin args f
  bin=$(command -v "$2") || die "$2 is not on PATH of this session"
  case "$2" in
    claude) args="${AGTERM_ORCH_CLAUDE_ARGS:-}" ;;
    codex) args="${AGTERM_ORCH_CODEX_ARGS:-}" ;;
  esac
  f="$STATE/run/$1.sh"
  {
    echo '#!/bin/sh'
    echo "# Starts the session $1. Written by the agterm-orchestrator scripts."
    echo "export PATH=$(sq "$PATH")"
    echo "exec $(sq "$bin") $args \"\$(cat $(sq "$3"))\""
  } > "$f"
  echo "$f"
}
