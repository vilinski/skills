#!/usr/bin/env python3
"""Extracts the turns that the owner typed from Claude Code transcripts.

Step 1 of the skill dream. No model, no network. It reads the transcripts that
changed since the last run (at most MAX_DAYS back), keeps only turns that a
person typed, removes work projects and secrets, and writes 1 file into
~/.claude/dream/pending/. The skill reads that folder in step 2.

Usage: extract.py [--quiet] [--now ISO] [--root DIR] [--home DIR]
Exit 0 also when nothing is new.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

MAX_DAYS = 7
DEFAULT_BUDGET_USD = 5.0
# Measured with Claude Opus 5.5 at list price, December 2026, 2 runs of 7 days:
# 203,000 characters cost 2.48 US dollars, 209,000 characters cost 1.46 US dollars.
# The mean is about 1 US dollar for each 100,000 characters. In the same test,
# Claude Fable 5.2 cost about 1.6 times and Claude Sonnet 5.5 about 0.45 times
# as much as Opus. The cost grows with the size of the turns, not with their count.
USD_PER_100K_CHARS = 1.0
TEXT_LIMIT = 3000      # characters of 1 user turn
REPLY_LIMIT = 1500     # characters of the assistant text before it (the end is kept)
DEFAULT_EXCLUDE: list[str] = []  # set "exclude" in config.json, for example for work projects

# Text that a program put into a user turn. Used when a transcript has no
# turnOrigin field (older Claude Code versions) and as a second check.
MACHINE_PREFIXES = (
    "<event ", "<task-notification", "<local-command", "<command-", "<bash-input>",
    "<bash-stdout>", "<wake ", "<project_claude_message", "<system-reminder>",
    "Your claude.ai usage limit has reset",
    "[Cross-session",
    "This session is being continued from a previous conversation",
)
ROLE_PROMPT = re.compile(
    r"You are (?:the|a|an) [\w -]{0,60}?\b(?:session|stage|worker|reviewer|reporter|agent|orchestrator)\b"
)

REDACTIONS = [
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S), "<private-key>"),
    (re.compile(r"(?i)\b(bearer)\s+[A-Za-z0-9._~+/=-]{12,}"), r"\1 <redacted>"),
    (re.compile(r"(?i)\b([A-Za-z0-9_]*(?:api[_-]?key|token|secret|passw(?:or)?d|credential)[A-Za-z0-9_]*)(\s*[:=]\s*)\S+"), r"\1\2<redacted>"),
    (re.compile(r"\b(?:sk|pk|ghp|gho|xox[abp]|AKIA|glpat|cf)[-_]?[A-Za-z0-9_-]{16,}"), "<redacted>"),
    (re.compile(r"\b[A-Fa-f0-9]{32,}\b"), "<redacted-hex>"),
    (re.compile(r"\b[A-Za-z0-9+/_-]{40,}={0,2}"), "<redacted-token>"),
]


def redact(text: str) -> str:
    for pattern, replacement in REDACTIONS:
        text = pattern.sub(replacement, text)
    return text


def parse_time(value: str) -> datetime | None:
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        return None


def text_of(entry: dict) -> str | None:
    """The typed text of a user entry, or None for tool results."""
    content = entry.get("message", {}).get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = [b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"]
        return "\n".join(parts) if parts else None
    return None


def is_typed_by_person(entry: dict, text: str) -> bool:
    if entry.get("isMeta") or entry.get("isSidechain"):
        return False
    origin = entry.get("origin")
    if isinstance(origin, dict) and origin.get("kind") and origin.get("kind") != "human":
        return False
    turn_origin = entry.get("turnOrigin")
    if turn_origin is not None and turn_origin != "human":
        return False
    if turn_origin is None and entry.get("entrypoint") == "sdk-cli":
        return False
    stripped = text.lstrip()
    if not stripped or stripped.startswith(MACHINE_PREFIXES):
        return False
    return ROLE_PROMPT.match(stripped) is None


ANSWER_MARKERS = ('"status": "answered"', '"status":"answered"', '"decision":"annotated"', '"decision": "annotated"',
                  '"decision":"approved"', '"decision": "approved"', "User has answered your questions")
ASK_ANSWER = re.compile(r'"([^"]{3,300})"="([^"]{1,600})"')
PLANNOTATOR_TAIL = "Treat the findings above as unverified review input"


def tool_result_texts(entry: dict):
    # Results of background work (for example a huddle page that was answered
    # later) come as "attachment" entries with text envelopes.
    attachment = entry.get("attachment")
    if isinstance(attachment, dict):
        for envelope in attachment.get("envelopes") or []:
            if isinstance(envelope, str):
                yield envelope
    content = entry.get("message", {}).get("content")
    if not isinstance(content, list):
        return
    for block in content:
        if not isinstance(block, dict) or block.get("type") != "tool_result":
            continue
        inner = block.get("content")
        if isinstance(inner, str):
            yield inner
        elif isinstance(inner, list):
            yield "\n".join(b.get("text", "") for b in inner if isinstance(b, dict))


def json_objects_around(text: str, marker: str):
    """The JSON objects in text that contain marker (huddle and plannotator print 1 object)."""
    decoder = json.JSONDecoder()
    found, start = [], 0
    while True:
        hit = text.find(marker, start)
        if hit < 0:
            return found
        start = hit + 1
        brace = text.rfind("{", 0, hit)
        while brace >= 0 and hit - brace < 400:
            try:
                obj, end = decoder.raw_decode(text, brace)
            except ValueError:
                brace = text.rfind("{", 0, brace)
                continue
            if end > hit:
                found.append(obj)
                start = end
            break


def question_prompt(question_id: str, tool_inputs: str) -> str:
    """The prompt of a huddle question, looked up in the spec that the assistant sent."""
    pattern = re.compile(r'["\']?id["\']?\s*:\s*["\']' + re.escape(question_id)
                         + r'["\'][^{}]{0,600}?["\']?prompt["\']?\s*:\s*["\']([^"\']{3,200})')
    matches = pattern.findall(tool_inputs)
    return matches[-1] if matches else ""


def answers_of(entry: dict, tool_inputs: str) -> list[str]:
    """The answers of the owner in a tool result: huddle pages, plannotator, AskUserQuestion."""
    out = []
    for text in tool_result_texts(entry):
        if not any(marker in text for marker in ANSWER_MARKERS):
            continue
        for obj in json_objects_around(text, '"answered"'):
            if obj.get("status") != "answered" or not isinstance(obj.get("answers"), dict):
                continue
            parts = []
            for qid, answer in obj["answers"].items():
                if not isinstance(answer, dict):
                    continue
                prompt = question_prompt(qid, tool_inputs)
                line = f"{prompt or qid}: " + "; ".join(answer.get("labels") or answer.get("selected") or ["(no choice)"])
                if answer.get("text"):
                    line += f" | note: {answer['text']}"
                parts.append(line)
            if parts:
                out.append("[huddle answer] " + " || ".join(parts))
        for marker in ('"decision"',):
            for obj in json_objects_around(text, marker):
                decision = obj.get("decision")
                if decision not in ("annotated", "approved"):
                    continue
                body = str(obj.get("message") or obj.get("feedback") or "").split(PLANNOTATOR_TAIL)[0].strip()
                if decision == "approved" or obj.get("nothingToSend"):
                    out.append("[plannotator] approved, no notes")
                else:
                    out.append("[plannotator notes] " + body)
        if "User has answered your questions" in text:
            pairs = ASK_ANSWER.findall(text)
            if pairs:
                out.append("[AskUserQuestion answer] " + " || ".join(f"{q}: {a}" for q, a in pairs))
    return out


def tool_input_text(entry: dict) -> str:
    blocks = entry.get("message", {}).get("content", [])
    if not isinstance(blocks, list):
        return ""
    texts: list[str] = []

    def collect(value):  # the raw strings, so that quotes in code stay unescaped
        if isinstance(value, str):
            texts.append(value)
        elif isinstance(value, dict):
            for item in value.values():
                collect(item)
        elif isinstance(value, list):
            for item in value:
                collect(item)

    for block in blocks:
        if isinstance(block, dict) and block.get("type") == "tool_use":
            collect(block.get("input", {}))
    return "\n".join(texts)


def assistant_text(entry: dict) -> str:
    blocks = entry.get("message", {}).get("content", [])
    if not isinstance(blocks, list):
        return ""
    return "\n".join(b.get("text", "") for b in blocks if isinstance(b, dict) and b.get("type") == "text")


def clip_head(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[:limit] + " [...]"


def clip_tail(text: str, limit: int) -> str:
    return text if len(text) <= limit else "[...] " + text[-limit:]


def read_entries(path: Path):
    with open(path, "rb") as handle:
        for raw in handle:
            try:
                yield json.loads(raw.decode("utf-8", errors="replace"))
            except json.JSONDecodeError:
                continue


def turns_of(path: Path, start: datetime, end: datetime, exclude: list[str]):
    """Yields the person-typed turns in [start, end) with the assistant text before each."""
    reply: list[str] = []
    tool_inputs = ""
    for entry in read_entries(path):
        kind = entry.get("type")
        if kind == "assistant" and not entry.get("isSidechain"):
            text = assistant_text(entry)
            if text:
                reply.append(text)
            tool_inputs = (tool_inputs + tool_input_text(entry))[-200_000:]
            continue
        if kind not in ("user", "attachment"):
            continue
        text = text_of(entry) if kind == "user" else None
        if text is None:
            # A tool result belongs to the running assistant turn, but it can hold
            # an answer of the owner (huddle page, plannotator, AskUserQuestion).
            if entry.get("isSidechain"):
                continue
            answers = answers_of(entry, tool_inputs)
            stamp = parse_time(entry.get("timestamp", ""))
            cwd = entry.get("cwd") or ""
            if not answers or stamp is None or not (start <= stamp < end):
                continue
            if any(mark in cwd or mark in str(path) for mark in exclude):
                continue
            for answer in answers:
                yield {
                    "time": stamp.astimezone(timezone.utc).isoformat(timespec="seconds"),
                    "project": path.parent.name,
                    "cwd": cwd,
                    "session": entry.get("sessionId") or path.stem,
                    "kind": "answer",
                    "assistant_before": redact(clip_tail("\n\n".join(reply), REPLY_LIMIT)),
                    "text": redact(clip_head(answer, TEXT_LIMIT)),
                }
            continue
        typed = is_typed_by_person(entry, text)
        before, reply = "\n\n".join(reply), []
        if not typed:
            continue
        stamp = parse_time(entry.get("timestamp", ""))
        if stamp is None or not (start <= stamp < end):
            continue
        cwd = entry.get("cwd") or ""
        if any(mark in cwd or mark in str(path) for mark in exclude):
            continue
        yield {
            "time": stamp.astimezone(timezone.utc).isoformat(timespec="seconds"),
            "project": path.parent.name,
            "cwd": cwd,
            "session": entry.get("sessionId") or path.stem,
            "kind": "typed",
            "assistant_before": redact(clip_tail(before, REPLY_LIMIT)),
            "text": redact(clip_head(text, TEXT_LIMIT)),
        }


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--quiet", action="store_true", help="print nothing when nothing is new")
    parser.add_argument("--now", help="end of the window, ISO time (tests)")
    parser.add_argument("--root", help="transcript root (default ~/.claude/projects)")
    parser.add_argument("--home", help="dream folder (default ~/.claude/dream)")
    args = parser.parse_args(argv)

    home = Path(args.home or Path.home() / ".claude" / "dream")
    root = Path(args.root or Path.home() / ".claude" / "projects")
    home.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(home, 0o700)  # also when the folder existed before with wider rights
    os.umask(0o077)

    config = load_json(home / "config.json", {})
    exclude = config.get("exclude", DEFAULT_EXCLUDE)
    budget = float(config.get("budget_usd", DEFAULT_BUDGET_USD))
    state = load_json(home / "state.json", {})

    end = parse_time(args.now) if args.now else datetime.now(timezone.utc)
    floor = end - timedelta(days=MAX_DAYS)
    start = max(parse_time(state.get("until", "")) or floor, floor)

    turns, seen, skipped_old = [], set(), 0
    for path in sorted(root.glob("*/*.jsonl")):
        try:
            mtime = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc)
        except OSError:
            continue
        if mtime < start:
            continue
        for turn in turns_of(path, start, end, exclude):
            key = (turn["session"], turn["text"][:200])
            if key in seen:
                continue
            seen.add(key)
            turns.append(turn)
    if state.get("until") and parse_time(state["until"]) and parse_time(state["until"]) < floor:
        skipped_old = 1

    turns.sort(key=lambda t: t["time"])
    pending = home / "pending"
    pending.mkdir(exist_ok=True)
    if turns:
        out = pending / f"{end.strftime('%Y%m%dT%H%M%SZ')}.jsonl"
        with open(out, "w", encoding="utf-8") as handle:
            for turn in turns:
                handle.write(json.dumps(turn, ensure_ascii=False) + "\n")
    state["until"] = end.isoformat(timespec="seconds")
    (home / "state.json").write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")

    chars = sum(len(t["text"]) + len(t["assistant_before"]) for t in turns)
    sessions = len({t["session"] for t in turns})
    if turns or not args.quiet:
        note = " (the last run was more than %d days ago: older turns skipped)" % MAX_DAYS if skipped_old else ""
        print(f"{len(turns)} turns, {sessions} sessions, {chars} characters, window {start:%Y-%m-%d %H:%M} to {end:%Y-%m-%d %H:%M} UTC{note}")
        print(pending_summary(pending, budget))
    return 0


def pending_summary(pending: Path, budget: float) -> str:
    """1 line about all pending files: their size, the cost estimate and the budget."""
    files = sorted(pending.glob("*.jsonl"))
    chars = 0
    for path in files:
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                turn = json.loads(line)
            except json.JSONDecodeError:
                continue
            chars += len(turn.get("text", "")) + len(turn.get("assistant_before", ""))
    estimate = chars / 100_000 * USD_PER_100K_CHARS
    verdict = "OVER BUDGET: ask the user before the analysis" if estimate > budget else "within budget"
    return (f"pending: {len(files)} files, {chars} characters, estimate about {estimate:.2f} USD "
            f"(rate measured with Claude Opus 5.5), budget {budget:.2f} USD, {verdict}")


if __name__ == "__main__":
    sys.exit(main())
