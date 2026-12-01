#!/usr/bin/env python3
"""Run worker sessions of an agterm orchestrator.

Run it in the orchestrator session, in the main checkout of the repository or in a worktree of it.
A worker runs only the command "report". It needs Python 3.8 or later, git and agtermctl.
list and cleanup decide with git alone when the branch was merged or fast-forwarded into the default
branch of origin. For a squash or a rebase, and for the number of a request, they ask gh (GitHub)
or glab (GitLab), chosen from the address of origin. Without that tool, cleanup keeps such a worker.
"orchestrator.py <command> -h" gives the options of each command.
"""
import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

SCRIPT = Path(__file__).resolve()
BRIEF = SCRIPT.parent.parent / "references" / "worker-brief.md"
SETTINGS = {
    "branch_prefix": ("AGTERM_ORCH_BRANCH_PREFIX", "feat/"),
    "claude_args": ("AGTERM_ORCH_CLAUDE_ARGS", ""),
    "codex_args": ("AGTERM_ORCH_CODEX_ARGS", ""),
}
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*(\.[A-Za-z0-9_-]+)*")


class Fail(Exception):
    """An error that stops the command with a message."""


def run(cmd, check=True, cwd=None, stdin=None):
    proc = subprocess.run(cmd, cwd=cwd, input=stdin, text=True, capture_output=True)
    if check and proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()
        raise Fail(f"{shlex.join(cmd)} failed: {detail}")
    return proc


def require(tool, why):
    if not shutil.which(tool):
        raise Fail(f"{tool} is not on PATH; {why}")


def read_json(path, default=None):
    return json.loads(path.read_text()) if path.exists() else default


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def address(session, pane):
    return f"{session}:{pane or 'left'}"


class Orchestrator:
    """The context of 1 command: the repository, the agterm session and the saved state."""

    def __init__(self):
        require("git", "the script works on a git repository")
        require("agtermctl", "the script controls agterm sessions")
        self.session = os.environ.get("AGTERM_SESSION_ID", "")
        if not self.session:
            raise Fail("run this inside an agterm session (AGTERM_SESSION_ID is empty)")
        self.address = address(self.session, os.environ.get("AGTERM_PANE_ID"))
        window = os.environ.get("AGTERM_WINDOW_ID", "")
        self.window = ["--window", window] if window else []
        proc = run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], check=False)
        if proc.returncode != 0:
            raise Fail("run this inside a git repository")
        self.common = Path(proc.stdout.strip())
        self.root = self.common.parent
        self.state = self.common / "agterm-orchestrator"
        self.worktree_dir = self.root / ".worktrees"
        self.address_file = self.state / "orchestrator-address"
        # An environment variable wins, then settings.json, then the default.
        saved = read_json(self.state / "settings.json", {})
        self.settings = {key: os.environ.get(env, saved.get(key, default))
                         for key, (env, default) in SETTINGS.items()}

    def ensure_layout(self):
        """Make the state directories and keep .worktrees/ out of git. Only commands that write call it."""
        for sub in ("briefs", "tasks", "workers"):
            (self.state / sub).mkdir(parents=True, exist_ok=True)
        exclude = self.common / "info" / "exclude"
        exclude.parent.mkdir(parents=True, exist_ok=True)
        if "/.worktrees/" not in (exclude.read_text().splitlines() if exclude.exists() else []):
            with exclude.open("a") as f:
                f.write("/.worktrees/\n")
        write_json(self.state / "settings.json", self.settings)

    def git(self, *args, check=True, path=None):
        return run(["git", "-C", str(path or self.root), *args], check=check)

    def agt(self, *args):
        """Run an agtermctl session or tree command in the window of the orchestrator."""
        return run(["agtermctl", *args, *self.window])

    def sessions(self):
        data = json.loads(self.agt("tree", "--json").stdout)
        return {s["id"]: s for w in data["result"]["tree"]["workspaces"] for s in w.get("sessions", [])}

    def pane_of(self, session_id):
        """The pane id of a new session. A pane id stays correct when the panes swap; "left" does not."""
        for _ in range(10):
            surfaces = self.sessions().get(session_id, {}).get("surfaces") or [{}]
            if surfaces[0].get("paneID"):
                return surfaces[0]["paneID"]
            time.sleep(1)
        return ""

    def record(self, name):
        return self.state / "workers" / f"{name}.json"

    def worker(self, name, live=None):
        """The record of 1 worker whose session still exists, or None."""
        record = read_json(self.record(name))
        if record is None:
            return None
        live = self.sessions() if live is None else live
        if record["id"] not in live:
            return None
        return {**record, "name": name, "status": live[record["id"]].get("status")}

    def workers(self):
        live = self.sessions()
        found = (self.worker(p.stem, live) for p in sorted((self.state / "workers").glob("*.json")))
        return [w for w in found if w]

    def worktrees(self):
        """The registered worktrees under .worktrees/, as {name: {"branch", "locked"}}.

        The branch is "" when the worktree has a detached HEAD.
        """
        result, entry = {}, None
        for line in self.git("worktree", "list", "--porcelain").stdout.splitlines():
            if line.startswith("worktree "):
                path = Path(line[len("worktree "):])
                entry = None
                if path.parent.resolve() == self.worktree_dir.resolve():
                    entry = result[path.name] = {"branch": "", "locked": False}
            elif entry is None:
                continue
            elif line.startswith("branch refs/heads/"):
                entry["branch"] = line[len("branch refs/heads/"):]
            elif line == "locked" or line.startswith("locked "):
                entry["locked"] = True
        return result

    def launch_command(self, agent, prompt_file):
        """The command that starts an agent with its prompt in a new session."""
        binary = shutil.which(agent)
        if not binary:
            raise Fail(f"{agent} is not on PATH of this session")
        # The session gets the PATH of the orchestrator, so it finds the same tools.
        return shlex.join([sys.executable, str(SCRIPT), "_launch", os.environ.get("PATH", ""),
                           str(prompt_file), binary, *shlex.split(self.settings[f"{agent}_args"])])

    def forward(self, to):
        """Forward each waiting message; acknowledge it only after the send."""
        while True:
            messages = json.loads(run(["agtermctl", "msg", "read", "--json"]).stdout)["result"].get("messages", [])
            if not messages:
                return
            for m in messages:
                sender = m.get("from") or "outside agterm"
                run(["agtermctl", "msg", "send", "--stdin", "--to", to],
                    stdin=f"[forwarded from {sender}]\n{m['body']}")
                # Acknowledge each message right after its send, so a later failure forwards nothing twice.
                run(["agtermctl", "msg", "ack", m["id"]])
                print(f"forwarded a message from {sender}")

    def default_ref(self):
        """The default branch of origin as a ref, for example origin/main."""
        base = self.git("symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD", check=False).stdout.strip()
        return base or "origin/main"

    def own_commits(self, branch, tip):
        """The number of commits that the worker made on its branch, from the reflog of the branch.

        A fast-forward or a merge of the default branch adds commits of other people to the branch,
        so only the reflog tells the commits of the worker. None when git has no reflog for the branch.
        """
        log = self.git("reflog", "show", "--format=%gs", branch, check=False)
        if log.returncode != 0 or not log.stdout.strip():
            return None
        own = ("commit", "cherry-pick", "revert")
        return sum(1 for subject in log.stdout.splitlines() if subject.startswith(own))

    def in_default(self, tip):
        """True when the commit is part of the default branch of origin, so a merge or a fast-forward took it."""
        return self.git("merge-base", "--is-ancestor", tip, self.default_ref(), check=False).returncode == 0

    def pull_requests(self, branch):
        """The pull or merge requests of a branch as {number, state, headRefOid}, or None when the host tool is missing or fails."""
        url = self.git("remote", "get-url", "origin", check=False).stdout
        if "github" in url:
            argv = ["gh", "pr", "list", "--state", "all", "--head", branch, "--json", "number,state,headRefOid"]
        else:
            argv = ["glab", "mr", "list", "--all", "--source-branch", branch, "-F", "json"]
        if not shutil.which(argv[0]):
            return None
        proc = run(argv, check=False, cwd=self.root)
        try:
            found = json.loads(proc.stdout) if proc.returncode == 0 else None
        except ValueError:
            return None
        if found is None or argv[0] == "gh":
            return found
        states = {"opened": "OPEN", "merged": "MERGED", "closed": "CLOSED"}
        return [{"number": m["iid"], "state": states.get(m["state"], m["state"].upper()), "headRefOid": m["sha"]}
                for m in found]


def cmd_start(o, args):
    if not NAME.fullmatch(args.name) or args.name.endswith(".lock"):
        raise Fail("use letters, digits, - and _ for the name, for example 42-retry-helper")
    task = Path(args.task_file)
    if not task.is_file():
        raise Fail(f"no task file {task}")
    if o.worker(args.name):
        raise Fail(f"a worker session named {args.name} runs already")
    wt = o.worktree_dir / args.name
    branch = o.settings["branch_prefix"] + args.name
    if args.resume:
        if o.worktrees().get(args.name, {}).get("branch") != branch:
            raise Fail(f"{wt} is not a worktree on the branch {branch}")
    else:
        if wt.exists():
            raise Fail(f"{wt} exists: use --resume or another name")
        o.git("fetch", "-q", "origin")
        o.git("worktree", "add", "-q", "-b", branch, str(wt), o.default_ref())

    o.ensure_layout()
    lines = [BRIEF.read_text().rstrip(), "", "## Your session", "",
             f"- Worktree: {wt}", f"- Branch: {branch}", f"- Main checkout: {o.root}",
             f"- Report command: {shlex.join([sys.executable, str(SCRIPT), 'report'])}"]
    if args.resume:
        lines.append("- Resume: an earlier session stopped in this worktree. "
                     "Read git log and git status first. Do not repeat finished work.")
    lines += ["", task.read_text()]
    brief = o.state / "briefs" / f"{args.name}.md"
    brief.write_text("\n".join(lines))
    o.address_file.write_text(o.address + "\n")
    out = o.agt("session", "new", "--parent", o.session, "--cwd", str(wt), "--name", args.name,
                "--no-select", "--wait", "--command", o.launch_command(args.agent, brief), "--json").stdout
    sid = json.loads(out)["result"]["id"]
    # Record the session first: if the pane lookup fails, the worker is still known.
    record = {"id": sid, "pane": "", "agent": args.agent}
    write_json(o.record(args.name), record)
    record["pane"] = o.pane_of(sid)
    write_json(o.record(args.name), record)
    print(f"started {args.name} ({args.agent}) in {wt} on branch {branch}")


def cmd_list(o, args):
    workers = {w["name"]: w for w in o.workers()}
    worktrees = o.worktrees()
    for name in sorted(set(workers) | set(worktrees)):
        branch = worktrees.get(name, {}).get("branch") or o.settings["branch_prefix"] + name
        session = f"session {workers[name]['id']}" if name in workers else "no session"
        tree = "worktree" if name in worktrees else "no worktree"
        where = worktrees.get(name)
        tip = o.git("rev-parse", "--verify", "-q", branch, check=False).stdout.strip()
        if not tip:
            work = "no branch"
        elif where and o.in_default(tip) and o.own_commits(branch, tip):
            work = f"merged into {o.default_ref()}"
        else:
            work = f"{o.git('rev-list', '--count', f'{o.default_ref()}..{tip}').stdout.strip()} commits ahead"
        prs = o.pull_requests(branch)
        pr = "" if prs is None else ("  no PR" if not prs else f"  #{prs[0]['number']} {prs[0]['state']}")
        print(f"{name}  {session}  {tree}  {branch}  {work}{pr}")


def cmd_wake(o, args):
    message = args.message or ("The orchestrator says: continue your task from where you stopped. "
                               "Do not repeat finished work.")
    for w in o.workers():
        pane = ["--pane-id", w["pane"]] if w.get("pane") else []
        # The agent needs the text and the Return key as 2 inputs.
        o.agt("session", "type", message, "--target", w["id"], *pane)
        o.agt("session", "type", "\r", "--target", w["id"], *pane)
        print(f"woke {w['name']}")


def cmd_close(o, args):
    w = o.worker(args.name)
    if not w:
        raise Fail(f"no worker session named {args.name}")
    o.agt("session", "close", "--target", w["id"])
    o.record(args.name).unlink()
    print(f"closed {args.name}")


def removable(o, name, branch, locked):
    """The commit of a worktree that can go and the commit of its remote branch, or the reason to keep it."""
    expected = o.settings["branch_prefix"] + name
    if branch != expected:
        return None, f"the worktree is on {branch or 'a detached HEAD'}, not on {expected}"
    if locked:
        return None, "the worktree is locked"
    wt = o.worktree_dir / name
    status = o.git("status", "--porcelain", "--untracked-files=all", path=wt, check=False)
    if status.returncode != 0:
        return None, "git status failed"
    if status.stdout.strip():
        return None, "uncommitted or untracked files"
    tip = o.git("rev-parse", "HEAD", path=wt).stdout.strip()
    # git decides a merge or a fast-forward. Only a squash or a rebase needs the host.
    if o.in_default(tip):
        if not o.own_commits(branch, tip):
            return None, "the worker made no commit on its branch"
    else:
        prs = o.pull_requests(branch)
        if prs is None:
            return None, f"the commit {tip} is not in {o.default_ref()}, and gh or glab does not show a merged request"
        if any(p["state"] == "OPEN" for p in prs):
            return None, "a pull request is open"
        if not any(p["state"] == "MERGED" and p["headRefOid"] == tip for p in prs):
            return None, f"the commit {tip} is not in {o.default_ref()}, and no merged pull request has it"
    # Ask the server: a clone with 1 branch has no remote-tracking branch for the worker.
    proc = o.git("ls-remote", "origin", f"refs/heads/{branch}", check=False)
    if proc.returncode != 0:
        return None, "the remote branch is unknown"
    remote = proc.stdout.split("\t")[0].strip()
    if remote and remote != tip:
        return None, f"the remote branch has the commit {remote}, not {tip}"
    return (tip, remote), ""


def command(root, *args, check=True):
    """A cleanup step that runs git in the main checkout."""
    argv = ["git", "-C", str(root), *args]
    return shlex.join(argv), lambda: run(argv, check=check)


def cmd_cleanup(o, args):
    """Remove each worker whose commit is in the default branch of origin or in a merged pull request."""
    o.git("fetch", "-q", "--prune", "origin")
    live = o.sessions()
    for name, tree in sorted(o.worktrees().items()):
        branch = tree["branch"]
        found, reason = removable(o, name, branch, tree["locked"])
        if not found:
            print(f"keep {name}: {reason}")
            continue
        tip, remote = found
        wt = o.worktree_dir / name
        w = o.worker(name, live)
        record = o.record(name)
        # Each step is a label and an action. The remote branch goes first,
        # so that a failure leaves everything for a retry.
        steps = []
        if remote:
            steps.append(command(o.root, "push", "-q", f"--force-with-lease=refs/heads/{branch}:{tip}",
                                 "origin", f":refs/heads/{branch}"))
        if w:
            argv = ["agtermctl", "session", "close", "--target", w["id"], *o.window]
            steps.append((shlex.join(argv), lambda: run(argv)))
        steps += [
            (f"remove {record}", lambda: record.unlink(missing_ok=True)),
            # Ignored build output can stop git worktree remove, so the directory goes too.
            command(o.root, "worktree", "remove", "--force", str(wt), check=False),
            (f"remove {wt}", lambda: wt.exists() and shutil.rmtree(wt)),
            # A squash merge leaves the branch unmerged for git, so it goes with -D.
            command(o.root, "branch", "-D", branch),
        ]
        print(f"remove {name}")
        for label, action in steps:
            if args.yes:
                action()
            else:
                print(f"  would run: {label}")
    if args.yes:
        o.git("worktree", "prune")


def cmd_handoff(o, args):
    """Start a new orchestrator, move the workers under it, and forward the waiting mail."""
    o.ensure_layout()
    skill = "the agterm-orchestrator skill" if args.agent == "claude" else "$agterm-orchestrator"
    prompt = o.state / "briefs" / "orchestrator.md"
    prompt.write_text("\n".join([
        f"You are the orchestrator of the repository {o.root}. Use {skill}.",
        f"Read {o.state / 'state.md'} first if it exists: it is the handoff of the last orchestrator.",
        "Then tell the owner in a few lines what runs and what waits for a decision, and ask how to continue.",
        "Start no worker before the owner says so.", ""]))
    out = o.agt("session", "new", "--cwd", str(o.root), "--name", args.name, "--no-select", "--wait",
                "--command", o.launch_command(args.agent, prompt), "--json").stdout
    new = json.loads(out)["result"]["id"]
    to = address(new, o.pane_of(new))
    # Workers report through the address file, so nothing is typed into them.
    o.address_file.write_text(to + "\n")
    for w in o.workers():
        o.agt("session", "move", "--target", w["id"], "--parent", new)
        print(f"moved {w['name']} under the new orchestrator")
    o.forward(to)
    print(f"started the orchestrator session {args.name} ({args.agent}) in {o.root}, address {to}")
    print("Now run orchestrator.py drain until it exits 0. Close this session only then.")


def cmd_drain(o, args):
    """Forward late mail; exit 0 when no worker is in a turn or waits for an answer."""
    if not o.address_file.exists():
        raise Fail("no new orchestrator: run orchestrator.py handoff first")
    to = o.address_file.read_text().strip()
    if to == o.address:
        raise Fail("the address file names this session: run orchestrator.py handoff first")
    end = time.time() + args.wait
    while True:
        # Check the workers first: a report sent before this check is in the mailbox for forward.
        busy = [w["name"] for w in o.workers() if w.get("status") in ("active", "blocked")]
        o.forward(to)
        if not busy:
            print(f"No worker is in a turn, and all mail is forwarded to {to}. Close this session now.")
            return 0
        if time.time() >= end:
            print("These workers are in a turn and can still report here: " + " ".join(busy))
            print("Keep this session open and run orchestrator.py drain again later.")
            return 3
        time.sleep(10)


def cmd_report(o, args):
    """Send a report from stdin to the current orchestrator."""
    if not o.address_file.exists():
        raise Fail(f"no orchestrator address in {o.address_file}")
    body = sys.stdin.read()
    if not body.strip():
        raise Fail("the report is empty: give it on stdin")
    to = o.address_file.read_text().strip()
    run(["agtermctl", "msg", "send", "--stdin", "--to", to], stdin=body)
    print(f"sent the report to {to}")


def launch(argv):
    """Start an agent with its prompt. agterm runs this as the command of a new session."""
    path, prompt_file, binary, *agent_args = argv
    prompt = Path(prompt_file).read_text()
    os.execve(binary, [binary, *agent_args, prompt], dict(os.environ, PATH=path))


def main(argv):
    if argv[:1] == ["_launch"]:
        launch(argv[1:])
    parser = argparse.ArgumentParser(prog="orchestrator.py", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("start", help="start a worker for one task")
    p.add_argument("name")
    p.add_argument("task_file")
    p.add_argument("--agent", choices=["claude", "codex"], default="claude")
    p.add_argument("--resume", action="store_true", help="start a new session in an existing worktree")
    p.set_defaults(func=cmd_start)
    sub.add_parser("list", help="list the workers and the worktrees").set_defaults(func=cmd_list)
    p = sub.add_parser("wake", help="type a message into each worker")
    p.add_argument("message", nargs="?")
    p.set_defaults(func=cmd_wake)
    p = sub.add_parser("close", help="close the session of one worker")
    p.add_argument("name")
    p.set_defaults(func=cmd_close)
    p = sub.add_parser("cleanup", help="remove the workers whose pull request is merged")
    p.add_argument("--yes", action="store_true", help="do it; without it, print what it would do")
    p.set_defaults(func=cmd_cleanup)
    p = sub.add_parser("handoff", help="hand over to a new orchestrator session")
    p.add_argument("--agent", choices=["claude", "codex"], default="claude")
    p.add_argument("--name", default="orchestrator")
    p.set_defaults(func=cmd_handoff)
    p = sub.add_parser("drain", help="forward late mail after a handoff")
    p.add_argument("--wait", type=int, default=0, help="seconds to repeat while a worker is busy")
    p.set_defaults(func=cmd_drain)
    sub.add_parser("report", help="worker: send a report from stdin to the orchestrator").set_defaults(func=cmd_report)
    args = parser.parse_args(argv)
    try:
        return args.func(Orchestrator(), args) or 0
    except Fail as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
