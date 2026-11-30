#!/bin/bash
# Close the session of one worker. The worktree and the branch stay.
# usage: close.sh <name>
here=$(cd "$(dirname "$0")" && pwd)
. "$here/lib.sh"

[ $# -eq 1 ] || die "usage: close.sh <name>"
id=$(worker_id "$1")
[ -n "$id" ] || die "no worker session named $1 under this session"
agt session close --target "$id" >/dev/null
rm -f "$STATE/workers/$1"
echo "closed $1"
