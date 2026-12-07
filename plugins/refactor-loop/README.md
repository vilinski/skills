# refactor-loop

A skill for Claude Code and Codex.
With it, the agent finds the big problems in the structure of a codebase.
It removes them in a loop, 1 issue in each `/goal` run.

Version 0.1.0 is the first version.
Each step of the loop ran 1 time on a copy of a small repository.

## How the loop works

1. `/refactor-loop analyze` finds new problems in the files with the most commits and bug fixes.
   It records each problem as an issue file in `docs/memory/issues/` and commits the issue files.
   It changes no code.
2. The owner decides the questions that wait for the owner.
3. `/refactor-loop goal p-0003` makes the `/goal` text for 1 issue.
   The user pastes the text into a new session in auto mode.
   The `/goal` run changes the code on its own branch and closes the issue.
4. The user reviews the branch and merges it.
   Then the next round starts.

The loop ends when no big problem is left and nothing waits for the owner, or after a maximum number of runs.
`/refactor-loop status` shows the open issues at each time.

## Issues in the repository

Each issue is a Markdown file with a TOML head, for example `state = "open"`.
So `grep` finds the open issues fast, and a closed issue is not recorded again.
`skills/refactor-loop/references/memory.md` gives the format and the search commands.

## Content

| Path | Content |
|---|---|
| `skills/refactor-loop/SKILL.md` | The actions `status`, `analyze` and `goal`, and the steps of the loop |
| `skills/refactor-loop/references/analysis.md` | The instructions for the analysis |
| `skills/refactor-loop/references/goal.md` | The steps and the template for the `/goal` text |
| `skills/refactor-loop/references/memory.md` | The format of the issues, decisions and settings, and the search commands |
| `skills/refactor-loop/agents/openai.yaml` | Name, short text and default prompt for the Codex user interface |
| `.claude-plugin/plugin.json` | Plugin manifest for Claude Code |
| `.codex-plugin/plugin.json` | Plugin manifest for Codex |
| `version.txt` | The version of the plugin, for release-please |

## Install

This plugin is part of the marketplace `vilinski` in the repository `vilinski/skills`.
The [README of the repository](../../README.md) gives the steps for Claude Code and Codex.

Claude Code:

```sh
claude plugin marketplace add \
  vilinski/skills
claude plugin install \
  refactor-loop@vilinski
```

In Claude Code 2.1.275 or later, 1 step is sufficient:

```
/plugin install refactor-loop --marketplace vilinski/skills
```

The `/goal` command of Codex is a feature that you must turn on: set `goals = true` in the section `[features]` of `config.toml`.

## Versions

The CI of the repository makes each new version from the commit messages.
[CONTRIBUTING.md](../../CONTRIBUTING.md) describes the steps.

## License

MIT, see `LICENSE`.
