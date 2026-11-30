#!/bin/bash
# Remove the work of every worker whose pull request is merged: the worker session, the
# worktree, the local branch and the remote branch.
# A worker is removed only when all of these are true:
#   - its worktree is on its own branch and has no uncommitted or untracked files,
#   - no pull request of the branch is open,
#   - a merged pull request of the branch has exactly the commit of the worktree.
# The remote branch is deleted only when it has the same commit.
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
  if ! st=$(git -C "$wt" status --porcelain --untracked-files=all 2>/dev/null); then echo "keep $name: git status failed"; continue; fi
  if [ -n "$st" ]; then echo "keep $name: uncommitted or untracked files"; continue; fi
  tip=$(git -C "$wt" rev-parse HEAD)
  if ! prs=$(cd "$ROOT" && gh pr list --state all --head "$br" --json state,headRefOid 2>/dev/null); then
    echo "keep $name: the pull requests are unknown"; continue
  fi
  if [ "$(printf '%s' "$prs" | jq '[.[] | select(.state == "OPEN")] | length')" != 0 ]; then
    echo "keep $name: a pull request is open"; continue
  fi
  if [ "$(printf '%s' "$prs" | jq --arg t "$tip" '[.[] | select(.state == "MERGED" and .headRefOid == $t)] | length')" = 0 ]; then
    echo "keep $name: no merged pull request has the commit $tip"; continue
  fi
  echo "remove $name"
  id=$(worker_id "$name")
  if [ -n "$id" ]; then run agt session close --target "$id"; fi
  run rm -f "$STATE/workers/$name"
  # A squash merge leaves the branch unmerged for git, so the branch is deleted with -D.
  # Ignored build output can stop git worktree remove, so the directory goes too.
  run git -C "$ROOT" worktree remove --force "$wt"
  if [ "$yes" = 1 ] && [ -d "$wt" ]; then rm -rf "$wt"; fi
  run git -C "$ROOT" branch -D "$br"
  remote=$(git -C "$ROOT" ls-remote origin "refs/heads/$br" 2>/dev/null | cut -f1)
  if [ "$remote" = "$tip" ]; then
    run git -C "$ROOT" push -q origin --delete "$br"
  elif [ -n "$remote" ]; then
    echo "keep the remote branch $br: it has the commit $remote, not $tip"
  fi
done
run git -C "$ROOT" worktree prune
