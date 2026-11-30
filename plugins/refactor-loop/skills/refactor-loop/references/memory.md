# Project memory of the refactor loop

The loop keeps its state in files of the repository.
Git versions these files, and a review sees them like code.

## Files

| Path | Content |
|---|---|
| `docs/memory/issues/<key>.md` | 1 issue: a problem, or a question for the owner |
| `docs/memory/decisions/<key>.md` | 1 decision of the owner. The answer to a question has the key of the question. |
| `docs/memory/areas/<name>.md` | Optional: how 1 area of the product works now |
| `docs/memory/refactor-loop.toml` | The settings of the current loop |

## Issue file

An issue file starts with a TOML head in a fenced code block with the info string `toml`.
After the head comes the text of the issue, in simple English.
The lines `Attempt:` come at the end of the file.

```toml
key = "p-0003"
kind = "problem"
area = "api-client"
state = "open"
title = "Two retry helpers in the API client"
date = "2026-11-30"
paths = "src/api/, src/http/retry.ts"
target = "One error type and one retry helper. All callers use them."
test_command = "npm test"
lint_command = "npm run lint"
principle = "Canonical Implementation"
size = "M"
risk = "The retry timing of uploads can change."
```

Write the keys in the order of the table.
Write each key at the start of a line, and each value on 1 line.

| Key | Content |
|---|---|
| `key` | The file name without `.md` |
| `kind` | `problem` or `question` |
| `area` | A short name for the area, in lower case, with `-` between words |
| `state` | `open`, `solved`, `rejected` or `split` |
| `title` | The issue in 1 short sentence |
| `date` | The date of the issue as YYYY-MM-DD |
| `parent` | Only for a part of a split issue: the key of the old issue |
| `paths` | The directories or files that the change touches, separated by commas. A directory ends with `/`. |
| `target` | The form after the change, in 1 to 3 sentences |
| `test_command` | The command that runs the tests for this area |
| `lint_command` | The command that runs the linter, or `none` when the project has no linter |
| `principle` | The principle that the code breaks |
| `size` | `S` (small): the change touches up to 3 files. `M` (medium): 4 to 10 files. `L` (large): more than 10 files. |
| `risk` | What can break, and if the change needs a product decision |

### Keys

- The analysis gives a problem the key `p-` and 4 digits, for example `p-0003`.
  The number is 1 more than the highest p number in `docs/memory/issues/`, or `0001` for the first issue.
- A `/goal` run gives a question the branch name with `-` for `/`, a dot and a number from 1, for example `refactor-p-0003.1`.
  So 2 runs on 2 branches never make the same key.

### Kinds

- `problem`: the analysis found the problem.
  A `/goal` run can solve it.
  The text gives the evidence: the paths and line numbers, and the number of commits and bug fixes from `git log`.
  It also names the code that the change deletes.
- `question`: a `/goal` run found a change that needs the owner.
  The text describes the change and gives 2 to 4 options with their effects and a recommendation.
  The last line of the text is `Settled when: <condition>`.

### States

| `state` | Meaning |
|---|---|
| `open` | The issue waits for a run or for the owner. |
| `solved` | The code has the target. A `/goal` run or the analysis set this state. |
| `rejected` | The owner does not want the change. |
| `split` | The analysis replaced the issue with smaller issues. Each part has `parent = "<key>"`. |

After the first commit of an issue file, only the line `state` changes, and lines `Attempt:` come at the end.
Do not delete an issue file.
A closed issue keeps its problem known, so the analysis does not record the problem again.

### Attempts

Each `/goal` run adds the line `Attempt: <date>, <branch>` at the end of its issue.
The run commits this line on the main branch before it starts the work.
So an attempt counts also when the owner does not merge the branch of the run.
After 2 attempts, the analysis splits the issue, or it gives the issue to the owner.

## Decisions

- A decision is valid when it has no line `Replaced by:` and no line `state = "superseded"`.
  Both rules count, so older decision files without a TOML head stay valid.
- A new decision uses the format of the decision files that the directory already has.
  If the directory has no decision file, copy the TOML head of the issue.
  Then set `kind = "decision"`, `state = "active"` and the date, and write the decision and its reason after the head.
- When a new decision replaces an old decision, mark the old decision file.
  Set `state = "superseded"` in a TOML head, or add the line `Replaced by: <key>` to a file without a TOML head.

## What waits for the owner

- A question without a valid decision: write the decision.
  If you reject the change, also set `state = "rejected"` in the issue file.
  If you accept the change, the issue stays open, and the next analysis lists it for a run.
- An issue that the analysis did not split, because it cannot split it or because it is a question: set `state = "rejected"`.
  Or change the code yourself, and then set `state = "solved"`.
- An issue with the mark "blocked: no baseline": write tests for the area in a separate task.
- An issue with the mark "blocked: tests fail": repair the failing tests in a separate task.

Commit these files on the main branch.

## Loop settings

```toml
loop_start = "2026-11-30"
max_runs = 10
```

- `loop_start`: the first day of the loop, as YYYY-MM-DD.
  Only the attempts from this day count.
- `max_runs`: the maximum number of `/goal` runs in the loop.

To start a new loop, set `loop_start` to the date of the day.

## Search

Each key in a TOML head starts a line, for example `state = "open"`.
So `grep` finds each key and each value.
Run these commands in the root of the repository.

Title of each open issue:

```sh
grep -l \
  '^state = "open"' \
  docs/memory/issues/*.md \
  | xargs -r grep -H \
    '^title = '
```

Open issues with `kind = "question"`:

```sh
grep -l \
  '^state = "open"' \
  docs/memory/issues/*.md \
  | xargs -r grep -l \
    '^kind = "question"'
```

Number of attempts of each open issue:

```sh
grep -l \
  '^state = "open"' \
  docs/memory/issues/*.md \
  | xargs -r grep -Hc \
    '^Attempt:'
```

State, title and paths of each issue:

```sh
grep -H \
  -e '^state = ' \
  -e '^title = ' \
  -e '^paths = ' \
  docs/memory/issues/*.md
```

Issues of 1 area, in each state:

```sh
grep -l \
  '^area = "api-client"' \
  docs/memory/issues/*.md
```

Runs of the current loop:

```sh
start=$(sed -n \
  's/^loop_start = "\(.*\)"/\1/p' \
  docs/memory/refactor-loop.toml)
grep -h \
  '^Attempt:' \
  docs/memory/issues/*.md \
  | awk -v start="$start" \
    '$2 >= start' \
  | wc -l
```
