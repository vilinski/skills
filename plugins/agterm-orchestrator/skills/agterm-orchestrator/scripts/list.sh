#!/bin/bash
# List the workers of this session (the orchestrator): session, worktree, branch and pull request.
# Also lists worktrees under .worktrees/ that have no worker session.
# usage: list.sh
here=$(cd "$(dirname "$0")" && pwd)
. "$here/lib.sh"

pr_state() { # <branch>
  command -v gh >/dev/null 2>&1 || { echo "-"; return; }
  (cd "$ROOT" && gh pr list --state all --head "$1" --json number,state \
    --jq 'if length == 0 then "no PR" else "#\(.[0].number) \(.[0].state)" end' 2>/dev/null) || echo "-"
}

workers=$(workers_json)
echo "$workers" | jq -r '.[] | [.name, .id] | @tsv' | while IFS=$'\t' read -r name id; do
  wt="$WT/$name"; br="$PREFIX$name"
  if [ -d "$wt" ]; then w="worktree"; else w="no worktree"; fi
  echo "$name  session $id  $w  $br  $(pr_state "$br")"
done
for dir in "$WT"/*/; do
  [ -d "$dir" ] || continue
  name=$(basename "$dir")
  if [ "$(echo "$workers" | jq -r --arg n "$name" 'map(select(.name == $n)) | length')" = 0 ]; then
    echo "$name  no session  worktree  $PREFIX$name  $(pr_state "$PREFIX$name")"
  fi
done
