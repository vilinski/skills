#!/bin/bash
# Start a worker for one task: a git worktree on its own branch and an agterm companion
# session of this session (the orchestrator) that runs Claude Code or Codex. The first prompt
# of the worker is the worker brief plus the task file.
#
# usage: start.sh <name> <task-file> [--agent claude|codex] [--resume]
#   <name>       worktree, branch and session name, for example 42-retry-helper
#   <task-file>  Markdown file with the task, see references/task-file.md
#   --agent      claude (default) or codex
#   --resume     the worktree exists already, for example after a worker session ended:
#                start a new session in it
here=$(cd "$(dirname "$0")" && pwd)
. "$here/lib.sh"

name=""; task=""; agent=claude; resume=0
while [ $# -gt 0 ]; do
  case "$1" in
    --agent) [ $# -ge 2 ] || die "--agent needs a value"; agent="$2"; shift 2 ;;
    --resume) resume=1; shift ;;
    -*) die "unknown option $1" ;;
    *) if [ -z "$name" ]; then name="$1"; elif [ -z "$task" ]; then task="$1"; else die "too many arguments"; fi; shift ;;
  esac
done
[ -n "$name" ] && [ -n "$task" ] || die "usage: start.sh <name> <task-file> [--agent claude|codex] [--resume]"
[ -f "$task" ] || die "no task file $task"
case "$name" in */*|.*|*..*) die "the name must not contain / or .. and must not start with ." ;; esac
case "$agent" in claude|codex) ;; *) die "--agent is claude or codex" ;; esac
[ -z "$(worker_id "$name")" ] || die "a worker session named $name runs already"

wt="$WT/$name"; br="$PREFIX$name"
if [ "$resume" = 1 ]; then
  [ -d "$wt" ] || die "no worktree $wt to resume"
else
  [ ! -e "$wt" ] || die "$wt exists: use --resume or another name"
  git -C "$ROOT" fetch -q origin
  git -C "$ROOT" worktree add -q -b "$br" "$wt" "$(base_ref)"
fi

brief="$STATE/briefs/$name.md"
{
  cat "$here/../references/worker-brief.md"
  echo
  echo "## Your session"
  echo
  echo "- Worktree: $wt"
  echo "- Branch: $br"
  echo "- Main checkout: $ROOT"
  echo "- Mailbox file: $MAILBOX_FILE"
  if [ "$resume" = 1 ]; then
    echo "- Resume: an earlier session stopped in this worktree. Read git log and git status first. Do not repeat finished work."
  fi
  echo
  cat "$task"
} > "$brief"

save_settings
echo "$ORCH_MAILBOX" > "$MAILBOX_FILE"
launcher=$(write_launcher "$name" "$agent" "$brief")
id=$(agt session new --parent "$ORCH" --cwd "$wt" --name "$name" --no-select --wait \
  --command "/bin/sh $(sq "$launcher")" --json | jq -r '.result.id')
[ -n "$id" ] && [ "$id" != null ] || die "agterm did not create the session"
echo "$id" > "$STATE/workers/$name"
echo "started $name ($agent) in $wt on branch $br"
