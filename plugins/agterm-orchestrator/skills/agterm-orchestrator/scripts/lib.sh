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
STATE="$common/agterm-orchestrator"            # briefs, launchers, tasks, workers, settings, state.md
WT="$ROOT/.worktrees"                          # one worktree per worker
ORCH="$AGTERM_SESSION_ID"                      # the orchestrator: the session that runs the script
ORCH_MAILBOX="$AGTERM_SESSION_ID:${AGTERM_PANE_ID:-left}"
MAILBOX_FILE="$STATE/mailbox"                 # the mailbox of the current orchestrator; workers read it
mkdir -p "$STATE/briefs" "$STATE/run" "$STATE/tasks" "$STATE/workers"

# All agterm calls address the window of the orchestrator, not the frontmost window.
WARGS=()
if [ -n "${AGTERM_WINDOW_ID:-}" ]; then WARGS=(--window "$AGTERM_WINDOW_ID"); fi
agt() { agtermctl "$@" ${WARGS[@]+"${WARGS[@]}"}; }

# Settings: an environment variable wins, then the settings file, then the default.
# start.sh and orchestrator.sh save them, so that the next orchestrator uses the same values.
setting() { # <key>
  if [ -f "$STATE/settings" ]; then sed -n "s/^$1=//p" "$STATE/settings" | tail -n 1; fi
}
PREFIX="${AGTERM_ORCH_BRANCH_PREFIX:-$(setting branch_prefix)}"; PREFIX="${PREFIX:-feat/}"
CLAUDE_ARGS="${AGTERM_ORCH_CLAUDE_ARGS-$(setting claude_args)}"
CODEX_ARGS="${AGTERM_ORCH_CODEX_ARGS-$(setting codex_args)}"
save_settings() {
  printf 'branch_prefix=%s\nclaude_args=%s\ncodex_args=%s\n' "$PREFIX" "$CLAUDE_ARGS" "$CODEX_ARGS" > "$STATE/settings"
}

# Keep the worktrees out of git status of the main checkout.
exclude="$common/info/exclude"
grep -qxF '/.worktrees/' "$exclude" 2>/dev/null || { mkdir -p "$common/info"; echo '/.worktrees/' >> "$exclude"; }

base_ref() { git -C "$ROOT" symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null || echo origin/main; }

# A worker is a session that start.sh recorded in $STATE/workers/<name> and that still exists.
workers_json() {
  local ids f name id out="[]"
  ids=$(agt tree --json | jq -r '.result.tree.workspaces[].sessions[].id')
  for f in "$STATE/workers"/*; do
    [ -f "$f" ] || continue
    name=$(basename "$f"); id=$(head -n 1 "$f")
    if printf '%s\n' "$ids" | grep -qxF "$id"; then
      out=$(printf '%s' "$out" | jq -c --arg id "$id" --arg n "$name" '. + [{id: $id, name: $n}]')
    fi
  done
  printf '%s\n' "$out"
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
    claude) args="$CLAUDE_ARGS" ;;
    codex) args="$CODEX_ARGS" ;;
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
