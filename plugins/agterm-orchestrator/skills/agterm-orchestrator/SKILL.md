---
name: agterm-orchestrator
description: Run several coding agents in parallel in agterm. Each task gets 1 worker session in its own git worktree, with a review before the pull request. Use it to start, list, wake, close or clean up worker sessions, or to start an orchestrator session. Also use it when the user asks to work on several tasks at the same time in agterm.
---

# agterm orchestrator

The orchestrator is the agent session in the main checkout of a repository.
It splits the work into tasks and starts 1 worker session for each task.
Each worker is a companion of the orchestrator session in agterm.
It works in its own git worktree and opens a pull request.
The orchestrator does not change code itself.

## Requirements

- agterm, with `agtermctl` on `PATH`.
  The scripts run only inside an agterm session.
- `git`, `jq`, and `gh` for the state of the pull requests.
- `claude` or `codex` on the `PATH` of the orchestrator session.
  A worker gets the same `PATH`.
- revmux and its skill, for the review in each worker.
- The skill `agterm` for all other agterm commands.

A worker runs without a person at its terminal.
Give it a permission mode that allows the whole workflow: edits, `git commit`, `git push`, `gh`, revmux and `agtermctl msg send`.
Set it with `AGTERM_ORCH_CLAUDE_ARGS` or `AGTERM_ORCH_CODEX_ARGS`, for example `--permission-mode auto` for Claude Code.
The owner decides the mode.

- In the Codex sandbox `workspace-write`, `git commit` and `agtermctl msg send` fail.
  They write outside the worktree: to the git directory of the main checkout and to the agterm socket.
- A new worker can stop at the trust question of Claude Code or Codex for its folder.
  Answer it in the worker session.
  Codex applies the answer to the root of the repository, so it asks only 1 time.

## Files

| Path | Content |
|---|---|
| `.worktrees/<name>/` | The worktree of 1 worker, on the branch `feat/<name>` |
| `.git/agterm-orchestrator/tasks/` | The task files that the orchestrator writes |
| `.git/agterm-orchestrator/briefs/` | The first prompt of each session: the worker brief and the task |
| `.git/agterm-orchestrator/workers/<name>` | The session id of 1 worker. The scripts find the workers through these files. |
| `.git/agterm-orchestrator/mailbox` | The mailbox address of the current orchestrator. Each worker reads it before each report. |
| `.git/agterm-orchestrator/settings` | The branch prefix and the agent options, for the next orchestrator |
| `.git/agterm-orchestrator/state.md` | The handoff of the orchestrator |

The scripts add `/.worktrees/` to `.git/info/exclude`.
Nothing in `.git/agterm-orchestrator/` is committed.
`AGTERM_ORCH_BRANCH_PREFIX` replaces the branch prefix `feat/`.
The scripts save this value and the agent options in `settings`.

## Scripts

The scripts are in `scripts/` next to this file.
Run them in the orchestrator session, in the main checkout or in a worktree of it.

| Script | What it does |
|---|---|
| `start.sh <name> <task-file> [--agent claude\|codex]` | Makes the worktree and its branch from the default branch of `origin`. Starts the worker session as a companion of this session. |
| `start.sh <name> <task-file> --resume` | Starts a new session in an existing worktree, for example after a worker session ended. |
| `list.sh` | Lists the workers with worktree, branch and pull request, and the worktrees without a session. |
| `wake.sh [message]` | Types a message into each worker, for example after a usage limit reset. |
| `close.sh <name>` | Closes 1 worker session. The worktree and the branch stay. |
| `cleanup.sh [--yes]` | Removes each worker whose pull request is merged: the session, the worktree, the local and the remote branch. Without `--yes`, it only prints what it would do. |
| `orchestrator.sh [--agent claude\|codex]` | Hands over to a new orchestrator session in the main checkout. It moves the workers under the new session, writes its address to the mailbox file, and forwards the waiting mail. The new session reads `state.md` first. |
| `orchestrator.sh --drain [--wait <seconds>]` | Forwards the mail that still comes to the old mailbox. Exits 0 when no worker is in a turn or waits for an answer. |

`AGTERM_ORCH_CLAUDE_ARGS` and `AGTERM_ORCH_CODEX_ARGS` add options to the agent command of a new session, for example a permission mode.

## The loop

1. Pick the tasks, for example open issues.
   Run independent tasks in parallel, about 3 to 5 at the same time.
   A task that needs the result of another task waits.
2. Put small tasks that change the same files into 1 task.
   Each pull request costs a full review.
3. Write 1 task file for each task, as `references/task-file.md` describes.
   Keep it in `.git/agterm-orchestrator/tasks/`.
4. Start each worker with `start.sh`.
5. Wait for the reports of the workers.
   A worker reports with `agtermctl msg send` to the address in the mailbox file.
   A mailbox hook can show the message as a prompt.
   Without such a hook, read the mailbox with `agtermctl msg read --ack`.
6. Answer the questions of the workers.
   Give each decision that belongs to the owner to the owner, for example a product question.
7. The owner decides who merges a pull request.
   Merge only when the owner allowed it.
   Before a merge, make sure that the branch contains the current default branch:
   `git merge-base --is-ancestor origin/main <head of the pull request>`.
   If it does not, tell the worker to merge the default branch into its branch.
   Then the worker runs 1 more review round with the profile `final`.
8. Right after each merge, update the main checkout with `git pull --ff-only`.
   Run `cleanup.sh`, read its output, then run `cleanup.sh --yes`.
   Tell the other workers that the default branch moved.
9. Open an issue for each follow-up task that a worker reports.
   Do not give the follow-up task to the same worker.

## Rules

- 1 session is 1 task.
  A worker that finished its pull request does not take the next task.
  Each new task gets a new worker with a new name, for example `42-retry-helper`.
- A worker never works in the main checkout.
- Keep the context of the orchestrator small.
  Give long work, for example the analysis of many issues, to a subagent.
- If the owner waits for the sessions to end, for example before a restart of agterm, start no new worker.
- A worker that a usage limit stopped does not continue by itself.
  After the reset, run `wake.sh`.
- Before the context of the orchestrator is full, write `state.md`: the commit of the default branch, the running workers, the open pull requests and the open decisions.
  Then run `orchestrator.sh`, and run `orchestrator.sh --drain` until it exits 0.
  Close this session only then: mail in agterm lives in the pane and goes with it.
  The script sees a running turn only when the agterm agent hooks set the session status.

## Workers

`references/worker-brief.md` is the first part of the prompt of each worker.
It gives the workflow: implementation with tests, the gate of the project, `/simplify`, the review with revmux, the pull request and the report.
A project adds its own rules in `AGENTS.md`.
