#!/bin/bash
# Send the same message to every worker of this session, for example after a usage limit
# reset: a stopped worker does not continue by itself.
# usage: wake.sh [message]
here=$(cd "$(dirname "$0")" && pwd)
. "$here/lib.sh"

msg="${1:-The orchestrator says: continue your task from where you stopped. Do not repeat finished work.}"
workers_json | jq -r '.[] | "\(.id) \(.name)"' | while read -r id name; do
  agt session type "$msg" --target "$id" >/dev/null
  agt session type $'\r' --target "$id" >/dev/null
  echo "woke $name"
done
