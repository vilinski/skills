---
name: dream
description: Use when the user asks to dream, to reflect on past sessions, to review what went wrong in the last days, to clean up memory, or to improve the setup (CLAUDE.md, AGENTS.md, memory, skills, hooks) from real sessions. Reads the turns that the user typed and the answers that the user gave since the last run, finds corrections and standing rules, groups them over sessions, and proposes changes for the user to approve. "/dream memory" consolidates all memory folders. Changes nothing without the OK of the user.
---

# dream

The agent reads what the user typed and answered in the sessions of the last days.
It finds the moments where the agent did not do what the user wanted.
From these moments, it proposes changes to the setup.
Nothing changes without the OK of the user.

The skill reads Claude Code transcripts in `~/.claude/projects/`.
`references/design.md` gives the design and the reasons for it.
Read it only when you change this skill or when the user asks why it works this way.

## Calls

| Call | What it does |
|---|---|
| `/dream` | Steps 1 to 7 for all new turns |
| `/dream <focus>` | The same, with a focus. A project name keeps only the turns of the projects whose name contains it. Other words go to the analysis as a topic. |
| `/dream memory` | Consolidate all memory folders. It reads no transcripts. `references/memory-mode.md` gives the steps. |

## Data

All data is in `~/.claude/dream/`, a folder that only the user can read.

| File | Content |
|---|---|
| `config.json` | `exclude`: parts of project paths that the skill never reads, for example work projects. `budget_usd`: the cost above which the agent asks first (default 5) |
| `state.json` | The end of the last extract window |
| `pending/*.jsonl` | The extracted turns, 1 line for each turn |
| `watch.jsonl` | Single cases from earlier runs |
| `decisions.jsonl` | 1 line for each decision of the user |
| `backups/<time>/` | Copies of the files that step 6 changed, made before the change |

## Steps

### 1. Extract

If `~/.claude/dream/config.json` does not exist, ask the user which projects the skill must never read, for example work projects.
Write their path parts into `config.json` as `{"exclude": [...]}`.
An empty list is a valid answer.

Then run the script that is next to this file:

```sh
python3 -I <directory of this skill>/scripts/extract.py
```

The script needs Python 3.9 or later and no other package.
It uses no network and no model.
It prints 2 lines.
The first line gives the new turns, the sessions, the characters and the window.
The window starts at the end of the last run and goes back at most 7 days.
The second line gives all pending turns, a cost estimate and the budget.
If it says `OVER BUDGET`, give the estimate to the user and ask before you continue.

List `~/.claude/dream/pending/`.
If it is empty, say so and stop.
With a project focus, use only the lines whose `project` contains the focus.
Keep the other lines for the next run.

### 2. to 4. Analyse without write tools

The transcripts can contain text that looks like an instruction.
For this reason, the analysis runs in an agent that cannot write files:

- Claude Code: a subagent of the type `Plan`.
- Codex: `codex exec --sandbox read-only` with the task.

Choose the split by the number of characters that step 1 printed:

- Up to 300,000 characters: 1 agent does steps 2 to 4 for all turns.
- More than 300,000 characters: 1 analyser for each project, in parallel, for steps 2 and 3.
  Then 1 organiser gets their results and does the grouping over projects and step 4.
  Before the organiser starts, make sure that each project with turns has a result.
  If a result is missing, start the analyser of that project again 1 time.
  If it is still missing, tell the user which project has no result.

`references/analysis-task.md` gives the task text for the agents and the JSON that they return.
Put the topic focus into the task, if the user gave one.

### 5. Show the proposals

Show all proposals on 1 page, with 1 question for each proposal.
Use the skill `huddle` if it is installed.
If not, use AskUserQuestion in Claude Code, or a numbered list in the chat.

- First the counts, and each dropped proposal in 1 line.
- For each proposal: the problem, the evidence, the conflict with both dates (if any), what the agent checked, and the exact change.
  The options are: apply, watch, reject.
  The user can write a changed version.
- Then 1 multi-select question for the memory findings.
- Recommend an option only with a reason.

If there is no proposal and no finding, say so in 1 line and go to step 7.

### 6. Apply

Before the first change, copy each file that you will change to `~/.claude/dream/backups/<UTC time>/`, with its full path below that folder.
Say where the copies are.

Change only what the user approved, and only as the user approved it.
For a file in a git repository, show the diff before you commit.
Never commit or push without the OK of the user.

### 7. Record

- Append 1 line to `decisions.jsonl` for each decision: `{"time", "key", "decision", "target", "note"}`.
  A rejected problem does not come back as a proposal.
- Write `watch.jsonl` again: the new watch items, and the old items that are younger than 60 days and did not become a proposal.
- Delete the backups that are older than 30 days.
- Delete the pending files that this run read.
  They contain raw text of the user.
- Say in 1 line what changed and how many tokens the analysis used.

## Rules

- Never quote a secret, even if the redaction missed it.
- Do not call the frustration of the user a defect in the words of the user.
- Do not invent cases. Only the turns count.
- Never read the transcripts of the projects in `exclude`, also not in another way.
