---
name: refactor-loop
description: Find the big structural problems of a codebase, record each one as an issue file in docs/memory/issues, and solve one issue in each /goal run. Use it to analyze a codebase for refactoring, to show the open refactoring issues, or to make the /goal text for one issue.
argument-hint: "[status | analyze | goal KEY [BRANCH] [MAX_TURNS]]"
disable-model-invocation: true
---

# Refactor loop

This skill finds the big problems in the structure of a codebase and removes them, 1 issue at a time.
Each issue is a file in `docs/memory/issues/` of the repository.
So each round knows the open, solved and rejected issues, and a person can search them with `grep`.

## Actions

The arguments of the call are: $ARGUMENTS

The first word of the arguments selects the action.
If the user names the action in words, use that action.
Without an action, do `status`.

| Action | What it does | Read first |
|---|---|---|
| `status` | Shows the open issues, the questions for the owner and the runs of the loop. Changes nothing. | `references/memory.md` |
| `analyze` | Finds new problems, records them as issues and gives the report of the round. Changes no code. | `references/analysis.md`, `references/memory.md` |
| `goal KEY [BRANCH] [MAX_TURNS]` | Makes the `/goal` text that solves the issue `KEY`. Changes nothing. | `references/goal.md` |

For `status`, run the commands of the section "Search" in `references/memory.md`.
If `docs/memory/issues/` does not exist, do not run the commands.
Say that the loop has no issues yet, and propose `analyze`.
Give the result as a short list: the open issues for a run, the items that wait for the owner, and the runs of the loop.

## The loop

1. `analyze` on the main branch.
2. The owner handles each item in the list "Waits for the owner".
   `references/memory.md`, section "What waits for the owner", gives the steps.
3. `goal KEY` for the recommended issue.
   The user pastes the text into a new Claude Code session, in auto mode, on the main branch.
4. The user reviews the branch of the run and merges it into the main branch.
5. The next round starts with `analyze` again.

The loop ends when the report starts with `Result: limit reached`.
It also ends when the report starts with `Result: no problem` and nothing waits for the owner.

## Rules

- Only a `/goal` run changes code.
  The actions of this skill change no code.
- Write issue files in simple English.
  Give reports and answers in the language of the user.
