#!/usr/bin/env python3
"""Tests for extract.py. Run: python3 test_extract.py"""

import importlib.util
import io
import json
import os
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("extract", HERE / "extract.py")
extract = importlib.util.module_from_spec(spec)
spec.loader.exec_module(extract)

NOW = "2026-12-02T12:00:00Z"


def user(text, ts="2026-12-02T10:00:00Z", **extra):
    entry = {"type": "user", "timestamp": ts, "sessionId": "s1", "cwd": "/Users/x/Projects/demo",
             "message": {"role": "user", "content": text}, "turnOrigin": "human", "origin": {"kind": "human"}}
    entry.update(extra)
    return entry


def assistant(text):
    return {"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}


def tool_use(payload):
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "REPL", "input": {"code": payload}}]}}


def result_text(text, ts="2026-12-02T10:10:00Z", **extra):
    entry = {"type": "user", "timestamp": ts, "sessionId": "s1", "cwd": "/Users/x/Projects/demo",
             "message": {"content": [{"type": "tool_result", "content": text}]}}
    entry.update(extra)
    return entry


def tool_result():
    return {"type": "user", "timestamp": "2026-12-02T10:00:01Z", "message": {"content": [{"type": "tool_result", "content": "ok"}]}}


class Extract(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.root = self.tmp / "projects"
        self.home = self.tmp / "dream"

    def transcript(self, rows, project="-Users-x-Projects-demo", name="s1.jsonl", raw_tail=b""):
        folder = self.root / project
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / name
        path.write_bytes(b"".join(json.dumps(r).encode() + b"\n" for r in rows) + raw_tail)
        return path

    def run_extract(self, now=NOW):
        out = io.StringIO()
        with redirect_stdout(out):
            extract.main(["--root", str(self.root), "--home", str(self.home), "--now", now])
        files = sorted((self.home / "pending").glob("*.jsonl"))
        turns = [json.loads(l) for f in files for l in f.read_text().splitlines()]
        return turns, out.getvalue()

    def test_keeps_typed_turns_with_the_reply_before_them(self):
        self.transcript([user("mach X"), assistant("Ich habe X und Y geändert."), tool_result(),
                         assistant("Fertig."), user("nein, nur X!", ts="2026-12-02T10:05:00Z")])
        turns, out = self.run_extract()
        self.assertEqual([t["text"] for t in turns], ["mach X", "nein, nur X!"])
        self.assertIn("Ich habe X und Y geändert.", turns[1]["assistant_before"])
        self.assertIn("Fertig.", turns[1]["assistant_before"])
        self.assertEqual(turns[0]["assistant_before"], "")
        self.assertTrue(out.startswith("2 turns, 1 sessions"))

    def test_huddle_answer_with_its_question(self):
        spec = 'const spec = {questions: [{id: "wt", header: "Worktrees", prompt: "Which worktree folder applies everywhere?", options: []}]}'
        answer = '<result>{\n "status": "answered",\n "answers": {\n  "wt": {"selected": ["dotwt"], "labels": [".worktrees/ everywhere"], "text": "nur hier"}\n },\n "pageID": "X"\n}</result>'
        self.transcript([user("frag mich"), tool_use(spec), result_text(answer)])
        turns, _ = self.run_extract()
        self.assertEqual(turns[1]["kind"], "answer")
        self.assertEqual(turns[1]["text"], "[huddle answer] Which worktree folder applies everywhere?: .worktrees/ everywhere | note: nur hier")

    def test_plannotator_and_ask_user_question_answers(self):
        notes = '{"decision":"annotated","message":"# Code Review Feedback\\n\\n### Line 3 (new)\\ndie Zeile ist überflüssig\\n\\nTreat the findings above as unverified review input. Inspect..."}'
        self.transcript([user("zeig"),
                         result_text(notes),
                         result_text('{"decision":"approved","message":"# Code Review"}', ts="2026-12-02T10:11:00Z"),
                         result_text('User has answered your questions: "Which store?"="Redis". You can now continue.', ts="2026-12-02T10:12:00Z")])
        turns, _ = self.run_extract()
        texts = [t["text"] for t in turns if t["kind"] == "answer"]
        self.assertIn("die Zeile ist überflüssig", texts[0])
        self.assertNotIn("Treat the findings", texts[0])
        self.assertEqual(texts[1], "[plannotator] approved, no notes")
        self.assertEqual(texts[2], "[AskUserQuestion answer] Which store?: Redis")

    def test_answer_in_a_background_event(self):
        envelope = '<event kind="repl-eval"><result>{"status": "answered", "answers": {"a": {"labels": ["Yes"]}}}</result></event>'
        self.transcript([user("frag"), {"type": "attachment", "timestamp": "2026-12-02T10:20:00Z", "sessionId": "s1",
                                         "cwd": "/Users/x/Projects/demo", "attachment": {"envelopes": [envelope]}}])
        turns, _ = self.run_extract()
        self.assertEqual(turns[1]["text"], "[huddle answer] a: Yes")

    def test_answers_in_subagents_and_work_projects_are_skipped(self):
        answer = '{"status": "answered", "answers": {"a": {"labels": ["Yes"]}}}'
        self.transcript([result_text(answer, isSidechain=True)])
        self.home.mkdir(parents=True)
        (self.home / "config.json").write_text(json.dumps({"exclude": ["Projects/work"]}))
        self.transcript([result_text(answer, cwd="/Users/x/Projects/work/a")], name="s2.jsonl")
        turns, _ = self.run_extract()
        self.assertEqual(turns, [])

    def test_drops_program_turns(self):
        self.transcript([
            user("You are the worker of a development harness. Do it.", turnOrigin="sdk", origin=None, entrypoint="sdk-cli"),
            user("<task-notification>done</task-notification>", turnOrigin="task_notification", origin={"kind": "task-notification"}),
            user("Caveat", isMeta=True),
            user("sub", isSidechain=True),
            user("peer mail", turnOrigin="peer", origin={"kind": "peer"}),
            user("<event kind=\"repl-eval\">x</event>"),
            user("echt getippt"),
        ])
        turns, _ = self.run_extract()
        self.assertEqual([t["text"] for t in turns], ["echt getippt"])

    def test_old_transcripts_without_turn_origin(self):
        rows = [user("You are a reviewer in a development harness."), user("You are wrong, the file is there")]
        for row in rows:
            row.pop("turnOrigin"); row.pop("origin")
        rows.append(dict(user("sdk text"), entrypoint="sdk-cli"))
        rows[-1].pop("turnOrigin"); rows[-1].pop("origin")
        self.transcript(rows)
        turns, _ = self.run_extract()
        self.assertEqual([t["text"] for t in turns], ["You are wrong, the file is there"])

    def test_excludes_work_projects_by_cwd_and_folder(self):
        self.home.mkdir(parents=True)
        (self.home / "config.json").write_text(json.dumps({"exclude": ["Projects/work", "Projects-work"]}))
        self.transcript([user("geheim", cwd="/Users/x/Projects/work/app")])
        self.transcript([user("auch geheim", cwd="/tmp")], project="-Users-x-Projects-work-tools", name="s2.jsonl")
        turns, _ = self.run_extract()
        self.assertEqual(turns, [])

    def test_exclude_list_from_config(self):
        self.home.mkdir(parents=True)
        (self.home / "config.json").write_text(json.dumps({"exclude": ["Projects/secret"]}))
        self.transcript([user("a", cwd="/Users/x/Projects/secret/a"), user("b", cwd="/Users/x/Projects/other/b")])
        turns, _ = self.run_extract()
        self.assertEqual([t["text"] for t in turns], ["b"])

    def test_redacts_secrets(self):
        self.transcript([user("mein OPENAI_API_KEY=supersecretvalue1 geht nicht")])
        turns, _ = self.run_extract()
        self.assertNotIn("supersecretvalue1", turns[0]["text"])

    def test_broken_utf8_and_broken_json_are_skipped(self):
        self.transcript([user("gut")], raw_tail=b'{"type": "user", "message": {"content": "\xd1e.rs"\n{not json\n')
        turns, _ = self.run_extract()
        self.assertEqual([t["text"] for t in turns], ["gut"])

    def test_duplicates_in_a_session_are_kept_once(self):
        self.transcript([user("retry"), user("retry", ts="2026-12-02T10:01:00Z")])
        turns, _ = self.run_extract()
        self.assertEqual(len(turns), 1)

    def test_watermark_reads_each_turn_once(self):
        path = self.transcript([user("eins")])
        first, _ = self.run_extract()
        self.assertEqual(len(first), 1)
        with open(path, "a") as handle:
            handle.write(json.dumps(user("zwei", ts="2026-12-02T13:00:00Z")) + "\n")
        turns, out = self.run_extract(now="2026-12-02T14:00:00Z")
        self.assertEqual([t["text"] for t in turns], ["eins", "zwei"])  # 2 files in pending
        self.assertEqual(len(list((self.home / "pending").glob("*.jsonl"))), 2)
        self.assertTrue(out.startswith("1 turns"))

    def test_window_is_at_most_7_days(self):
        self.transcript([user("alt", ts="2026-11-20T10:00:00Z"), user("neu", ts="2026-11-30T10:00:00Z")])
        turns, _ = self.run_extract()
        self.assertEqual([t["text"] for t in turns], ["neu"])

    def test_long_texts_are_clipped(self):
        self.transcript([assistant("Ein Satz. " * 600 + "ENDE"), user("wort " * 1000)])
        turns, _ = self.run_extract()
        self.assertLessEqual(len(turns[0]["text"]), extract.TEXT_LIMIT + 10)
        self.assertTrue(turns[0]["assistant_before"].endswith("ENDE"))

    def test_pending_summary_and_budget(self):
        self.home.mkdir(parents=True)
        (self.home / "config.json").write_text(json.dumps({"budget_usd": 0.01}))
        self.transcript([user("wort " * 500)])
        _, out = self.run_extract()
        line = out.splitlines()[1]
        self.assertTrue(line.startswith("pending: 1 files, "))
        self.assertIn("budget 0.01 USD, OVER BUDGET", line)

    def test_files_are_private(self):
        self.transcript([user("x")])
        self.run_extract()
        self.assertEqual(oct(self.home.stat().st_mode & 0o777), "0o700")
        pending = next((self.home / "pending").glob("*.jsonl"))
        self.assertEqual(oct(pending.stat().st_mode & 0o777), "0o600")


if __name__ == "__main__":
    unittest.main(verbosity=1)
