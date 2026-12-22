#!/usr/bin/env python3
"""PreToolUse hook for ExitPlanMode: the user reviews the plan with nitpickrs.

Notes of the user deny the tool call, and Claude gets the notes as the reason.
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
        "Change the plan for each note, then call ExitPlanMode again.",
        "",
    ]
    for n in notes:
        place = n.get("at", "")
        quote = n.get("quote")
        head = f'- At {place}, on "{quote}":' if quote else f"- At {place}:"
        lines.append(f"{head} {n.get('note', '')}")
    return "\n".join(lines)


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
    try:
        notes = json.loads(run.stdout).get("notes") or []
    except (ValueError, AttributeError):
        return
    if not notes:
        return
    json.dump(
        {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": reason(notes),
            }
        },
        sys.stdout,
    )


if __name__ == "__main__":
    main()
