#!/bin/bash
# Start a new orchestrator session in the main checkout of this repository, for example to
# hand over from an orchestrator whose context is full. The new session reads state.md first.
# usage: orchestrator.sh [--agent claude|codex] [--name <session name>]
here=$(cd "$(dirname "$0")" && pwd)
. "$here/lib.sh"

agent=claude; sname=orchestrator
while [ $# -gt 0 ]; do
  case "$1" in
    --agent) [ $# -ge 2 ] || die "--agent needs a value"; agent="$2"; shift 2 ;;
    --name) [ $# -ge 2 ] || die "--name needs a value"; sname="$2"; shift 2 ;;
    *) die "usage: orchestrator.sh [--agent claude|codex] [--name <session name>]" ;;
  esac
done
case "$agent" in
  claude) skill="the agterm-orchestrator skill" ;;
  codex) skill='$agterm-orchestrator' ;;
  *) die "--agent is claude or codex" ;;
esac

prompt="$STATE/briefs/orchestrator.md"
{
  echo "You are the orchestrator of the repository $ROOT. Use $skill."
  echo "Read $STATE/state.md first if it exists: it is the handoff of the last orchestrator."
  echo "Then tell the owner in a few lines what runs and what waits for a decision, and ask how to continue."
  echo "Start no worker before the owner says so."
} > "$prompt"
launcher=$(write_launcher "orchestrator" "$agent" "$prompt")
agtermctl session new --cwd "$ROOT" --name "$sname" --no-select --wait \
  --command "/bin/sh $(sq "$launcher")" >/dev/null
echo "started the orchestrator session $sname ($agent) in $ROOT"
