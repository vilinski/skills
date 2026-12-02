---
name: agterm-orchestrator
description: Run several coding agents in parallel in agterm. Each task gets 1 worker session in its own git worktree, with a review before the pull request. Use it to start, list, wake, close or clean up workers, or to hand over to a new orchestrator. Also use it when the user asks to work on several tasks at the same time in agterm.
---

# agterm orchestrator

The orchestrator is the agent session in the main checkout of a repository.
It splits the work into tasks and starts 1 worker session for each task.
Each worker is a companion of the orchestrator session in agterm.
It works in its own git worktree and opens a pull request.
The orchestrator does not change code itself.

## Requirements

- agterm, with `agtermctl` on `PATH`.
  The script runs only inside an agterm session.
- Python 3.8 or later.
  The script needs no other package and no shell, so it runs wherever Python and agterm run.
- `git`.
  `git` decides alone when a worker branch was merged or fast-forwarded into the default branch of `origin`.
  For a squash or a rebase, and for the number of a request, the script asks `gh` on GitHub or `glab` on GitLab.
  It chooses the tool from the address of `origin`.
  Without the tool, `cleanup` keeps such a worker.
- `claude` or `codex` on the `PATH` of the orchestrator session.
  A worker gets the same `PATH`.
- revmux and its skill, for the review in each worker.
- The skill `agterm` for all other agterm commands.

A worker runs without a person at its terminal.
Give it a permission mode that allows the whole workflow: edits, `git commit`, `git push`, the host tool (`gh` or `glab`), revmux and `agtermctl msg send`.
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
| `.git/agterm-orchestrator/workers/<name>.json` | The session id and the pane of 1 worker. The script finds the workers through these files. |
| `.git/agterm-orchestrator/orchestrator-address` | The mailbox address (`SESSION:PANE`) of the current orchestrator. The command `report` reads it. The mailbox itself is in agterm, in the memory of the pane. |
| `.git/agterm-orchestrator/settings.json` | The branch prefix and the agent options, for the next orchestrator |
| `.git/agterm-orchestrator/state.md` | The handoff of the orchestrator |

The script adds `/.worktrees/` to `.git/info/exclude`.
Nothing in `.git/agterm-orchestrator/` is committed.
`AGTERM_ORCH_BRANCH_PREFIX` replaces the branch prefix `feat/`.
The script saves this value and the agent options in `settings.json`.

## Script

The script is `scripts/orchestrator.py` next to this file.
Run it in the orchestrator session, in the main checkout or in a worktree of it, for example:

```sh
python3 \
  <skill directory>/scripts/orchestrator.py \
  list
```

| Command | What it does |
|---|---|
| `start <name> <task-file> [--agent claude\|codex]` | Makes the worktree and its branch from the default branch of `origin`. Starts the worker session as a companion of this session. |
| `start <name> <task-file> --resume` | Starts a new session in an existing worktree on the branch of the worker, for example after a worker session ended. |
| `list` | Lists the workers with worktree, branch and pull request, and the worktrees without a session. |
| `wake [message]` | Types a message into each worker, for example after a usage limit reset. |
| `close <name>` | Closes 1 worker session. The worktree and the branch stay. |
| `cleanup [--yes]` | Removes each worker whose commit is in the default branch of `origin`, or has a merged pull request with exactly that commit: the remote branch, the session, the worktree and the local branch. Without `--yes`, it only prints what it would do. |
| `handoff [--agent claude\|codex]` | Hands over to a new orchestrator session in the main checkout. It moves the workers under the new session, writes its address to the address file, and forwards the waiting mail. The new session reads `state.md` first. |
| `drain [--wait <seconds>]` | Forwards the mail that still comes to the old mailbox. Exits 0 when no worker is in a turn or waits for an answer. |
| `report` | Only for a worker: sends the report on stdin to the current orchestrator. |

`AGTERM_ORCH_CLAUDE_ARGS` and `AGTERM_ORCH_CODEX_ARGS` add options to the agent command of a new session, for example a permission mode.

## The loop

1. Pick the tasks, for example open issues.
   Run independent tasks in parallel, about 3 to 5 at the same time.
   A task that needs the result of another task waits.
2. Put small tasks that change the same files into 1 task.
   Each pull request costs a full review.
3. Write 1 task file for each task, as `references/task-file.md` describes.
   Keep it in `.git/agterm-orchestrator/tasks/`.
4. Start each worker with `orchestrator.py start`.
5. Wait for the reports of the workers.
   A worker reports with the command `report`, which sends an agterm message to this session.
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
   If 2 or more pull requests change the same files, recommend an order for the merge.
8. Right after each merge, update the main checkout with `git pull --ff-only`.
   Run `orchestrator.py cleanup`, read its output, then run `orchestrator.py cleanup --yes`.
   Tell the other workers that the default branch moved.
   After a group of merges, run the gate of the project on the new default branch yourself.
   2 pull requests that pass alone can break the build together.
9. Open an issue for each follow-up task that a worker reports.
   Do not give the follow-up task to the same worker.

## The owner looks at a change

Show a change in the UI to the owner as pictures.
Do not only tell the owner to find and start the app.

1. Give the capture to 1 subagent.
   It uses the steps from the report of the worker to get to each changed state.
2. The subagent captures only the window of the test instance, by its window id.
   It never captures the full screen.
   If it must click or type, it makes sure before each event that the front window belongs to the process of the test instance.
   If it does not, the subagent stops.
   Synthetic input can go into other windows of the owner, for example a chat.
3. The subagent keeps the screen awake during the run, for example with `caffeinate`.
   It saves the pictures outside the repository.
4. For each state, it saves the full window and a crop of the changed area, at least 600 pixels wide.
   Show the crop, so that small details are large enough.
   If the change is about colours, it captures each theme.
5. Show the pictures to the owner on 1 page, with 1 question for each decision, for example with the skill `huddle`.
   Put the commands for the live version next to the pictures: the branch, the build, how to stop an old instance, and the start with its own state directories.
   Without own state directories, a new instance can connect to the old one, and the owner sees the old version.
6. After the owner asked for changes, ask the next time only about the changed items.
   Do not ask again about the items that the owner accepted.

## Rules

- 1 session is 1 task.
  A worker that finished its pull request does not take the next task.
  Each new task gets a new worker with a new name, for example `42-retry-helper`.
- A worker never works in the main checkout.
- Keep the context of the orchestrator small.
  Give long work, for example the analysis of many issues, to a subagent.
- If the owner waits for the sessions to end, for example before a restart of agterm, start no new worker.
- Keep the open decisions of the owner in 1 issue.
  Do not repeat them in each message.
- If you run a revmux round yourself while the owner watches, show its TUI in an agterm overlay.
- A worker that a usage limit stopped does not continue by itself.
  After the reset, run `orchestrator.py wake`.
- Before the context of the orchestrator is full, write `state.md`: the commit of the default branch, the running workers, the open pull requests and the open decisions.
  Then run `orchestrator.py handoff`, and run `orchestrator.py drain` until it exits 0.
  Close this session only then: mail in agterm lives in the pane and goes with it.
  The script sees a running turn only when the agterm agent hooks set the session status.

## Workers

`references/worker-brief.md` is the first part of the prompt of each worker.
It gives the workflow: implementation with tests, the gate of the project, `/simplify`, the review with revmux, the pull request and the report.
A project adds its own rules in `AGENTS.md`.
