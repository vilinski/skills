#!/bin/bash
# Hand over to a new orchestrator session in the main checkout of this repository, for example
# when the context of this orchestrator is full.
#
# usage: orchestrator.sh [--agent claude|codex] [--name <session name>]
#          Start the new session, move every worker under it, write its mailbox address to the
#          mailbox file that the workers read before each report, and forward the mail that waits
#          in this mailbox. The new session reads state.md first.
#        orchestrator.sh --drain [--wait <seconds>]
#          Forward the mail that waits in this mailbox to the new orchestrator. Exit 0 when no
#          worker is in a turn or waits for an answer, so that no report can come here any more.
#          Exit 3 otherwise.
#          With --wait, repeat for up to that many seconds.
# Close this session only after --drain exits 0: mail in agterm lives in the pane and goes
# with it. A running turn is visible only when the agterm agent hooks set the session status.
here=$(cd "$(dirname "$0")" && pwd)
. "$here/lib.sh"

# Forward each waiting message to the new mailbox, and acknowledge it only after the send.
forward() { # <mailbox>
  local json m id from body
  while :; do
    json=$(agtermctl msg read --json) || die "cannot read the mailbox of this session"
    [ "$(printf '%s' "$json" | jq '.result.messages | length')" -gt 0 ] || return 0
    while read -r m; do
      id=$(printf '%s' "$m" | jq -r .id)
      from=$(printf '%s' "$m" | jq -r .from)
      body=$(printf '%s' "$m" | jq -r .body)
      printf '[forwarded from %s]\n%s\n' "$from" "$body" | agtermctl msg send --stdin --to "$1" >/dev/null \
        || die "cannot forward the message $id; it stays in this mailbox"
      agtermctl msg ack "$id" >/dev/null
      echo "forwarded a message from $from"
    done < <(printf '%s' "$json" | jq -c '.result.messages[]')
  done
}

# Print the names of the workers whose agent is in a turn or waits for an answer.
busy_workers() {
  local ids
  ids=$(workers_json | jq -c '[.[].id]')
  agt tree --json | jq -r --argjson ids "$ids" \
    '.result.tree.workspaces[].sessions[] | select(.id as $i | $ids | index($i)) | select(.status == "active" or .status == "blocked") | .name'
}

if [ "${1:-}" = "--drain" ]; then
  wait=0
  if [ "${2:-}" = "--wait" ]; then wait="${3:?--wait needs a number of seconds}"; fi
  [ -f "$MAILBOX_FILE" ] || die "no new orchestrator: run orchestrator.sh first"
  mailbox=$(cat "$MAILBOX_FILE")
  [ "$mailbox" != "$ORCH_MAILBOX" ] || die "the mailbox file names this session: run orchestrator.sh first"
  end=$(( $(date +%s) + wait ))
  while :; do
    # Check the workers first: a report sent before this check is in the mailbox for forward.
    busy=$(busy_workers)
    forward "$mailbox"
    if [ -z "$busy" ]; then
      echo "No worker is in a turn, and all mail is forwarded to $mailbox. Close this session now."
      exit 0
    fi
    if [ "$(date +%s)" -ge "$end" ]; then
      echo "These workers are in a turn and can still report here:" $busy
      echo "Keep this session open and run orchestrator.sh --drain again later."
      exit 3
    fi
    sleep 10
  done
fi

agent=claude; sname=orchestrator
while [ $# -gt 0 ]; do
  case "$1" in
    --agent) [ $# -ge 2 ] || die "--agent needs a value"; agent="$2"; shift 2 ;;
    --name) [ $# -ge 2 ] || die "--name needs a value"; sname="$2"; shift 2 ;;
    *) die "usage: orchestrator.sh [--agent claude|codex] [--name <session name>] | --drain [--wait <seconds>]" ;;
  esac
done
case "$agent" in
  claude) skill="the agterm-orchestrator skill" ;;
  codex) skill='$agterm-orchestrator' ;;
  *) die "--agent is claude or codex" ;;
esac

save_settings
prompt="$STATE/briefs/orchestrator.md"
{
  echo "You are the orchestrator of the repository $ROOT. Use $skill."
  echo "Read $STATE/state.md first if it exists: it is the handoff of the last orchestrator."
  echo "Then tell the owner in a few lines what runs and what waits for a decision, and ask how to continue."
  echo "Start no worker before the owner says so."
} > "$prompt"
launcher=$(write_launcher "orchestrator" "$agent" "$prompt")
new=$(agt session new --cwd "$ROOT" --name "$sname" --no-select --wait \
  --command "/bin/sh $(sq "$launcher")" --json | jq -r '.result.id')
[ -n "$new" ] && [ "$new" != null ] || die "agterm did not create the session"

pane=""
for _ in 1 2 3 4 5 6 7 8 9 10; do
  pane=$(agt tree --json | jq -r --arg id "$new" '.result.tree.workspaces[].sessions[] | select(.id == $id) | .surfaces[0].paneID // empty')
  [ -n "$pane" ] && break
  sleep 1
done
mailbox="$new:${pane:-left}"
echo "$mailbox" > "$MAILBOX_FILE"

# The workers read the mailbox file before each report, so nothing is typed into them.
workers_json | jq -r '.[] | "\(.id) \(.name)"' | while read -r id name; do
  agt session move --target "$id" --parent "$new" >/dev/null
  echo "moved $name under the new orchestrator"
done
forward "$mailbox"
echo "started the orchestrator session $sname ($agent) in $ROOT, mailbox $mailbox"
echo "Now run orchestrator.sh --drain until it exits 0. Close this session only then."
