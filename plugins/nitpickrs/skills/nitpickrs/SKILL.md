---
name: nitpickrs
description: Ask the user a question with options, or get the notes of the user on a markdown plan, as a page in the overlay of agterm or ngterm. Use in a session of agterm or ngterm when you need a decision between options, or when the user must review a plan or a document before you continue. Triggers on nitpickrs, "ask me in the overlay", "let me annotate the plan", "review this plan with me".
---

# nitpickrs

nitpickrs shows a page in the overlay of the terminal and prints the answer of the user as 1 line of JSON.
It needs a session of agterm or ngterm (`AGTERM_SESSION_ID` or `NGTERM_SESSION_ID`).

If `nitpickrs --version` fails, nitpickrs is not installed.
Stop and tell the user to install it: `cargo install --git https://github.com/vilinski/nitpickrs --tag v0.3.1`.

## Ask a question

Write the question to a file, then run `nitpickrs ask FILE`.

```markdown
---
ask: Which store for sessions?
---
- *Redis | already runs the job queue
  + sub-ms reads
  - another service
- Postgres table | no new service
```

- Each `- ` line at column 0 is an option. The text after ` | ` is its subtitle.
- `*` before the label marks the option that you recommend. The page selects it at the start.
- Indented `+ ` and `- ` lines are the pros and cons of the option above.
- `multi: true` in the frontmatter lets the user select several options.
- The id of an option is its label in lower case, with one `-` for each run of characters that are not letters or digits: `Postgres table` gives `postgres-table`.

The user can also write a note, with or without an option.

- `--timeout SECS`: the countdown, 90 seconds by default. Typing in the answer restarts it.

## Review a plan

Run `nitpickrs review FILE.md`.
The user clicks a block or selects text, writes notes, and presses Send.
In a mermaid diagram, the user can also write a note on a node or an edge.

- `--timeout SECS`: the countdown, 600 seconds by default. A change of a note restarts it.
- `--idle SECS`: the page sends the notes and closes after this time without input, 240 by default.
- `--notes FILE`: the output of an earlier run. The page shows its notes read-only, and the new output has only new notes.

After you changed the plan, save the output to a file and run the review again with `--notes`.

In Claude Code, a hook of this plugin starts the review itself when you call `ExitPlanMode`.
When the call is denied with notes of the user, change the plan for each note and call `ExitPlanMode` again.
Do not start a second review of the same plan yourself.

## The time

A round lasts at most 600 seconds, or the value of `--timeout` when it is larger.
The user can pause the countdown, and a pause has no limit.
When the time runs out while the user writes, the user can start a new round.
So the command can run longer than 10 minutes.
Run it in the background when you can, and read the output when it ends.
If not, set the longest limit that your shell call permits.

## The result

| Exit code | Output | Meaning |
|---|---|---|
| 0 | `{"status":"answered","a":{"q1":["redis"],"note":"..."}}` | The answer to `ask`. `q1` has the ids of the selected options and can be empty. `note` is optional. |
| 0 | `{"status":"reviewed","notes":[{"at":"h2:Rollout/p3","quote":"switch DNS","note":"who owns this?"}]}` | The notes of `review`. `at` is the block: the heading, then the type and number of the block below it. `quote` is the selected text, when there is one. In a diagram, `at` is the node or the edge, for example `diagram1/node:plan`. |
| 2 | `{"status":"dismissed"}` | The user closed the page. Do not ask the same thing again at once. |
| 4 | `{"status":"timeout"}` | No answer in time. `review` adds the notes that the user wrote until then. |
| 3 | message on stderr | No session of agterm or ngterm. Ask in the chat. |
| 1 | message on stderr | An error, for example a file that has the wrong format. |

An empty list of notes with the status `reviewed` means that the user accepts the plan.
Do not invent an answer after `dismissed` or `timeout`: ask the user in the chat what to do.
