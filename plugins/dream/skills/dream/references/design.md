# Design of dream

## Goal

Agents write rules and memories during their work.
Over many sessions, these rules get duplicates, contradictions and stale facts.
The same mistakes come back, and the user corrects the agent again.

dream reads what the user typed and answered, finds the corrections, and proposes 1 change for each problem.
The user approves or rejects each change.

## Why the user turns, and not each prompt

An earlier approach judged each prompt with a small model at the moment the user sent it.
On 52 labelled cases, a local model found about half of the real complaints.
dream lets a strong model read whole turns with the reply before them, some days later, in 1 batch.

## Flow

```text
transcripts -> 1 extract (script) -> 2 find corrections (agent without write tools)
            -> 3 group over sessions -> 4 compare with the setup
            -> 5 page with proposals -> 6 apply what the user approved
            -> 7 record the decisions
```

## Decisions

1. **Script for the extract.**
   The extract needs no model.
   It reads only the turns since the last run, at most 7 days, and removes noise before a model sees the text.
   In 1 test day, 117 of 156 "user" turns were prompts that programs wrote: role prompts, task notifications and messages of subagents.
2. **Typed turns and answers.**
   The script keeps the turns that a person typed (the transcript fields `turnOrigin` and `origin.kind` are "human", with prefixes and role-prompt patterns as a fallback for older transcripts).
   It also keeps the answers of the user on question pages (huddle, plannotator, AskUserQuestion), also when they come as background events.
   Without the answers, a run missed a decision that the user made on the same day.
3. **Analysis without write tools.**
   Transcripts can contain text that looks like an instruction.
   An agent without write tools cannot act on it.
4. **2 sessions or a standing rule.**
   A single case goes to a watch list.
   A proposal needs the same problem in 2 sessions, or a standing rule of the user ("always", "never", "from now on").
5. **The newer statement wins only when it is plainly a correction.**
   Otherwise the conflict goes to the user with both dates and sources.
   A passing remark in 1 session never replaces a recorded decision.
6. **Check the facts.**
   The agent checks each fact that a proposal rests on (the file, the line, the command) before the page shows it.
7. **The order of the levers.**
   First fix the environment or a tool, then a hook or a check, then change an existing rule, then a new memory, and only then a new rule for all projects.
   A rule that did not fire in the window is not removed for that reason.
8. **Approval for each change.**
   Nothing changes without the OK of the user.
9. **No raw text stays.**
   The pending turns are deleted after each run.
10. **Excluded projects.**
    The user names projects that the skill never reads, for example work projects.

## Measured

- 1 day, 124 sessions: 43 typed turns after the filter, 3 corrections, 4 proposals; about 89,000 tokens.
- 7 days, 25 sessions: 188 turns, 26 corrections, 8 standing rules, 6 proposals; about 193,000 tokens, 10 minutes.
- `/dream memory` on 193 memory files in 3 parallel agents: 59 findings; about 307,000 tokens.

- 1 more run of 7 days (198 turns, 209,000 characters) on 3 models, with the same task:

  | Model | Cost | Corrections | Proposals |
  |---|---|---|---|
  | Claude Sonnet 5.5 | 0.66 USD | 18 | 1 |
  | Claude Opus 5.5 | 1.46 USD | 23 | 5 |
  | Claude Fable 5.2 | 2.38 USD | 25 | 7 |

  Sonnet dropped the most important problem of the window.
  Opus was the only model that found its cause in the code of a tool.
  Fable found the most problems.
  For this reason, the analysis runs on the model of the session, and Sonnet is not the default.

These numbers come from 1 user and are not a benchmark.

11. **Cost control.**
    The script estimates the cost from the characters, with a rate measured on 1 run, and the agent asks above a budget.
    The analysis prompt asks for few turns, because each turn sends the whole context again.
12. **Backups and a coverage check.**
    The files are copied before a change.
    In a split run, each project must have a result before the organiser starts.

## Comparison with Claude Managed Agents "Dreams"

Dreams is an API job that reads a memory store and up to 100 sessions, and writes a new, reorganised memory store.
dream takes these ideas from Dreams and from its cookbook recipe "Dreaming with a dynamic workflow": the newer value wins only on a plain correction, check the facts, start small, a focus for the run, a mode that consolidates memory, few turns for each agent, a cost estimate with a budget, backups, a coverage check, and the rule that injected text is never a finding.
dream is different on purpose:

- Dreams writes a complete new store. dream proposes single changes, and the user approves each one.
- Dreams keeps the transcripts until you delete them. dream deletes its raw turns after each run.

## Open

- Codex sessions as a second source.
- A test set with labels for step 2.
