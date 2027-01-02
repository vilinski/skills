#!/usr/bin/env python3
"""PreToolUse hook for ExitPlanMode: the user and Claude discuss the plan on the page of nitpickrs.

The page stays open between the calls of this hook, and it shows each edit of the plan file.
New messages or an invalid review mark stop the tool call. Claude gets the reason, edits the plan
file and calls ExitPlanMode again. If the review ends without approval or fails, Claude Code must
ask the user, also in auto mode. After an approval the hook prints nothing, and the normal approval
of the plan goes on.

register.tsx finds the messages to Claude by parts of their text and draws them as a quiet line.
Change both files together.
"""
import json
import os
import shutil
import subprocess
import sys

# A script of Claude Code (code mode) stops after 10 minutes, also while its call of ExitPlanMode
# waits for this hook. So the hook ends earlier and asks Claude to call again.
SCRIPT_SECONDS = 480
# A little less than the limit in hooks.json. After that limit, the plan would pass without a question.
HOOK_SECONDS = 86000


def plan_file(tool_input):
    """Returns the path of the file that Claude edits in plan mode, or None."""
    path = tool_input.get("planFilePath")
    return path if isinstance(path, str) and os.path.isfile(path) else None


def in_script(event):
    """True when a script of Claude Code makes the call. Only then the id starts with `repl_`."""
    return str(event.get("tool_use_id", "")).startswith("repl_")


def reason(path, status, notes):
    """Writes the messages as the text that Claude reads."""
    if status == "dismissed":
        first = "The review ended without approval. The plan does not contain these messages."
    else:
        first = "The user sent these messages. The review page is still open and shows each edit."
    lines = [
        first,
        f"Write each message and your reply into the plan file {path}. Follow the nitpickrs skill.",
        "Leave a blank line before and after each discussion. Start all lines in column 1.",
        "Use <!-- nitpickrs:open --> or <!-- nitpickrs:resolved --> on a line of its own.",
        "Put each message on a separate line with > 💬 You · or > 🤖 Agent · at the start.",
        "After > 💬 You · write only the exact words of the user. nitpickrs looks for them.",
        "If a message is about a diagram node or a selected text, name it in your reply.",
        "End each discussion with <!-- /nitpickrs --> on its own line.",
        "An address that ends with d and a number, such as h2:Storage/d1, is a reply:",
        "append it to that discussion, counted from the top below its heading.",
        "End each resolved discussion with your own message.",
        "For replacements use ~~old~~<!-- nitpickrs:delete --> new.",
        "Run no shell command now: the page would hide a question about its permission.",
        "Then call ExitPlanMode again. In a script, make only this call. Keep the discussions until approval.",
        "",
    ]
    for n in notes:
        # JSON strings keep each place and quote on 1 line, and register.tsx finds their end.
        place = json.dumps(n.get("at", ""), ensure_ascii=False)
        quote = n.get("quote")
        head = f"- At {place}, on {json.dumps(quote, ensure_ascii=False)}" if quote else f"- At {place}"
        again = " (again, because the plan does not contain it)" if n.get("again") else ""
        lines.append(f"{head}{again}: {n.get('note', '')}")
    return "\n".join(lines)


def decide(decision, message):
    """Prints the decision for the tool call: `deny` tells Claude the reason, `ask` the user."""
    json.dump(
        {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": decision,
                "permissionDecisionReason": message,
            }
        },
        sys.stdout,
    )


def main():
    if os.environ.get("NITPICKRS_PLAN_HOOK") == "0":
        return
    if not (os.environ.get("AGTERM_SESSION_ID") or os.environ.get("NGTERM_SESSION_ID")):
        return
    if not shutil.which("nitpickrs"):
        return
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return
    path = plan_file(event.get("tool_input") or {})
    if not path:
        return
    try:
        run = subprocess.run(
            ["nitpickrs", "review", path],
            capture_output=True,
            text=True,
            check=False,
            timeout=SCRIPT_SECONDS if in_script(event) else HOOK_SECONDS,
        )
    except subprocess.TimeoutExpired:
        decide(
            "deny",
            "The user did not answer yet. The review page is still open, and this is no error. "
            "Call ExitPlanMode again now. Do nothing else: check nothing and run no command.",
        )
        return
    except OSError as e:
        decide("ask", f"The nitpickrs review failed. {e}")
        return
    if run.returncode == 1 and "invalid nitpickrs review mark" in run.stderr:
        decide("deny", f"Correct the review mark and call ExitPlanMode again. {run.stderr.strip()}")
        return
    try:
        result = json.loads(run.stdout)
        status, notes = result.get("status"), result.get("notes") or []
    except (ValueError, AttributeError):
        status, notes = None, []
    if notes:
        decide("deny", reason(path, status, notes))
    elif status != "reviewed":
        first = "The nitpickrs review ended without approval." if status else "The nitpickrs review failed."
        decide("ask", f"{first} {run.stderr.strip()}".strip())


if __name__ == "__main__":
    main()
