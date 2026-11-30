#!/bin/bash
# Remove the work of every worker whose pull request is merged: the worker session, the
# worktree, the local branch and the remote branch.
# A worker is removed only when its worktree is on its own branch, has no uncommitted
# changes, and the pull request of the branch has the state MERGED.
# usage: cleanup.sh          dry run: print what it would do
#        cleanup.sh --yes    do it
here=$(cd "$(dirname "$0")" && pwd)
. "$here/lib.sh"

command -v gh >/dev/null 2>&1 || die "gh is not on PATH; it gives the state of the pull requests"
yes=0
[ "${1:-}" = "--yes" ] && yes=1
run() { if [ "$yes" = 1 ]; then "$@"; else echo "would run: $*"; fi; }

git -C "$ROOT" fetch -q --prune origin
for dir in "$WT"/*/; do
  [ -d "$dir" ] || continue
  wt=${dir%/}; name=$(basename "$wt"); br="$PREFIX$name"
  cur=$(git -C "$wt" symbolic-ref --quiet --short HEAD 2>/dev/null || true)
  if [ "$cur" != "$br" ]; then echo "keep $name: the worktree is on ${cur:-a detached HEAD}, not on $br"; continue; fi
  if [ -n "$(git -C "$wt" status --porcelain 2>/dev/null)" ]; then echo "keep $name: uncommitted changes"; continue; fi
  state=$(cd "$ROOT" && gh pr list --state all --head "$br" --json state --jq '.[0].state // "none"' 2>/dev/null) || state="unknown"
  if [ "$state" != "MERGED" ]; then echo "keep $name: pull request $state"; continue; fi
  echo "remove $name"
  id=$(worker_id "$name")
  if [ -n "$id" ]; then run agtermctl session close --target "$id"; fi
  # A squash merge leaves the branch unmerged for git, so the branch is deleted with -D.
  # Ignored build output can stop git worktree remove, so the directory goes too.
  run git -C "$ROOT" worktree remove --force "$wt"
  if [ "$yes" = 1 ] && [ -d "$wt" ]; then rm -rf "$wt"; fi
  run git -C "$ROOT" branch -D "$br"
  if git -C "$ROOT" ls-remote --exit-code --heads origin "$br" >/dev/null 2>&1; then
    run git -C "$ROOT" push -q origin --delete "$br"
  fi
done
run git -C "$ROOT" worktree prune
