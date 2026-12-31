#!/usr/bin/env python3
"""PreToolUse hook for ExitPlanMode: the user reviews the plan with nitpickrs.

A note or an invalid review mark stops the tool call. Claude gets the reason.
In each other case the hook prints nothing, and the normal approval of the plan goes on.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

# The countdown of the page. A change of a note restarts it, and the user can pause it.
# The limit in hooks.json is much longer, so that Claude Code does not stop the hook during a review.
REVIEW_SECONDS = "570"


def plan_text(tool_input):
    """Returns the plan from the tool input, or from the plan file."""
    plan = tool_input.get("plan")
    if isinstance(plan, str) and plan.strip():
        return plan
    path = tool_input.get("planFilePath")
    if isinstance(path, str) and os.path.isfile(path):
        with open(path, encoding="utf-8") as f:
            return f.read()
    return ""


def reason(notes):
    """Writes the notes as the text that Claude reads."""
    lines = [
        "The user reviewed the plan and wrote these notes.",
        "Keep each note and reply in the same Markdown plan. Follow the nitpickrs skill.",
        "Leave a blank line before and after each discussion. Start all lines in column 1.",
        "Use <!-- nitpickrs:open --> or <!-- nitpickrs:resolved --> on a line of its own.",
        "Put each message on a separate line with > 💬 You · or > 🤖 Agent · at the start.",
        "End each discussion with <!-- /nitpickrs --> on its own line.",
        "An address that ends with d and a number, such as h2:Storage/d1, is a reply:",
        "append it to that discussion, counted from the top below its heading.",
        "End each resolved discussion with your own message.",
        "For replacements use ~~old~~<!-- nitpickrs:delete --> new.",
        "Call ExitPlanMode again. Keep the discussion until approval.",
        "",
    ]
    for n in notes:
        place = n.get("at", "")
        quote = n.get("quote")
        head = f'- At {place}, on "{quote}":' if quote else f"- At {place}:"
        lines.append(f"{head} {n.get('note', '')}")
    return "\n".join(lines)


def deny(message):
    """Return the notes or a line number that Claude can correct."""
    json.dump(
        {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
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
    plan = plan_text(event.get("tool_input") or {})
    if not plan.strip():
        return
    with tempfile.TemporaryDirectory(prefix="nitpickrs-plan-") as tmp:
        path = os.path.join(tmp, "plan.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write(plan)
        try:
            run = subprocess.run(
                ["nitpickrs", "review", path, "--timeout", REVIEW_SECONDS],
                capture_output=True,
                text=True,
                check=False,
            )
        except OSError:
            return
    if run.returncode == 1 and "invalid nitpickrs review mark" in run.stderr:
        deny(f"Correct the review mark and call ExitPlanMode again. {run.stderr.strip()}")
        return
    try:
        notes = json.loads(run.stdout).get("notes") or []
    except (ValueError, AttributeError):
        return
    if notes:
        deny(reason(notes))


if __name__ == "__main__":
    main()
