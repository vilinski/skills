# nitpickrs

A skill for Claude Code and Codex.
With it, the agent asks the user a question, or discusses a markdown plan with the user, with the program [nitpickrs](https://github.com/vilinski/nitpickrs).
The program shows a page in the overlay of the terminal agterm or ngterm and prints the answer as compact JSON.

Install nitpickrs 0.6.0 or later and make sure it is on `PATH`.
Use an agterm or ngterm session for the overlay.
The `clean` command works outside a terminal session.

```sh
cargo install \
  --git https://github.com/vilinski/nitpickrs \
  --tag v0.6.0 \
  --locked
```

## Review a plan

The page stays open while the agent works on the plan.

- Click a block, click a diagram node or select text, and write a message. Enter sends it.
- The agent gets the message as soon as it waits for you, edits the plan and answers below the same passage.
- The open page shows each edit. Answer the agent in the field below the discussion.
- Select Preview to read the plan without discussions and marked deletions.
- Press Approve when the plan is ready. Each discussion must be resolved and end with a reply of the agent.
- Press Escape to close the page without approval. In Preview or in a field, the first Escape closes only that.
  In a field below a block, it also deletes the text that you did not send.

The agent keeps your messages and its replies in the Markdown plan.
After the approval, the agent runs `nitpickrs clean FILE.md` on the plan.
This command removes the discussions and the marked deletions.
It keeps ordinary quotations and unmarked strikethroughs.
See the [example in the skill](skills/nitpickrs/SKILL.md#keep-the-discussion-in-the-same-file).

## Content

| Path | Content |
|---|---|
| `skills/nitpickrs/SKILL.md` | How the agent writes a question file, starts a plan review and reads the result |
| `hooks/hooks.json`, `hooks/review_plan.py` | The hook that opens the plan review when Claude Code leaves the plan mode |
| `hooks/register.tsx`, `tests/register.test.ts` | The mod that draws the messages of the review without an error, and its tests (`claude plugin test`) |
| `skills/nitpickrs/agents/openai.yaml` | Name, short text and default prompt for the Codex user interface |
| `.claude-plugin/plugin.json` | Plugin manifest for Claude Code |
| `.codex-plugin/plugin.json` | Plugin manifest for Codex |
| `version.txt` | The version of the plugin, for release-please |

## Hook for the plan review

The plugin has a hook on the tool `ExitPlanMode` of Claude Code.
When Claude finishes a plan in a session of agterm or ngterm, the hook opens the plan with `nitpickrs review`.

- When you send a message, Claude gets it, changes the plan and answers. The page stays open and shows the change.
- If a review mark is invalid, the hook gives Claude the line number to correct.
- When you approve the plan on the page, the normal approval of Claude Code goes on. In auto mode, Claude Code can start the work without another question.
- When the review ends without approval or fails, Claude Code asks you about the plan, also in auto mode.
  If Claude did not write all your messages into the plan, it gets them first, and the page opens again.

The hook can send your messages to Claude only as a refusal of `ExitPlanMode`, and Claude Code draws a refusal as an error.
For this reason, the plugin also has a [mod](https://code.claude.com/docs/en/plugins/mods/overview) that draws your messages in place of the error.
It needs no settings. Press ctrl+o to see the full text that Claude reads.
If mods are off or you resume an old session, Claude Code can draw the error text again. The review works the same.

The hook waits for you for at most 1 day.
If Claude calls `ExitPlanMode` from a script (code mode), the hook ends after 8 minutes, and Claude calls it again. The page stays open.
It opens the plan file that Claude Code names in the call of `ExitPlanMode`.
Without this file, the hook does nothing.
The hook needs `python3`.
To turn the hook off, set the environment variable `NITPICKRS_PLAN_HOOK=0`.

## Install

This plugin is part of the marketplace `vilinski` in the repository `vilinski/skills`.
The [README of the repository](../../README.md) gives the steps for Claude Code and Codex.

Claude Code:

```sh
claude plugin marketplace add \
  vilinski/skills
claude plugin install \
  nitpickrs@vilinski
```

In Claude Code 2.1.275 or later, 1 step is sufficient:

```
/plugin install nitpickrs --marketplace vilinski/skills
```

## License

MIT, see `LICENSE`.
