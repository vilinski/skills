# Task file

The orchestrator writes 1 task file for each worker.
`orchestrator.py start` adds it after the worker brief.
Keep it short: the worker reads the code itself.

## Example

This example is illustrative.

```markdown
# Task: 42-retry-helper

- Issue: #42
- Goal: one retry helper for the API client. All callers use it.
- Done when: the old helpers are deleted, the gate passes and the review is clean.
- Scope: src/api/, src/http/retry.ts
- Do not touch: src/ui/
- Other workers: 43-error-type (src/api/errors.ts)
- Design note first: yes
- Decisions already made: the public error codes stay.
```

## Lines

| Line | Content |
|---|---|
| `Issue` | The issue or the ticket of the task |
| `Goal` | What is true after the task, in 1 to 3 sentences |
| `Done when` | The conditions that the worker can check |
| `Scope` | The directories and files that the task changes |
| `Do not touch` | What stays as it is |
| `Other workers` | The other running workers and the files they change |
| `Design note first` | `yes` when the worker must send a short plan to the orchestrator before it implements |
| `Decisions already made` | Decisions of the owner that the worker must not ask again |
