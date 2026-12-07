# agterm-orchestrator

A skill for Claude Code and Codex.
With it, an orchestrator session runs several coding agents in parallel in agterm.
Each task gets its own worker session in its own git worktree.

## How it works

1. The orchestrator writes 1 task file for each task.
2. `orchestrator.py start` makes a worktree and a branch, and starts a worker session as a companion of the orchestrator session.
   The worker runs Claude Code or Codex.
3. The worker implements the task, runs the gate of the project, `/simplify` and a revmux review, and opens a pull request.
   It reports to the orchestrator through the agterm mailbox.
4. After the merge, `orchestrator.py cleanup` closes the session and removes the worktree and the branches.

`skills/agterm-orchestrator/SKILL.md` gives the scripts, the loop and the rules.

## Content

| Path | Content |
|---|---|
| `skills/agterm-orchestrator/SKILL.md` | The roles, the scripts, the loop and the rules |
| `skills/agterm-orchestrator/references/worker-brief.md` | The first prompt of each worker: rules and workflow |
| `skills/agterm-orchestrator/references/task-file.md` | The form of a task file |
| `skills/agterm-orchestrator/scripts/orchestrator.py` | The commands `start`, `list`, `wake`, `close`, `cleanup`, `handoff` and `drain`, and `report` for the workers |
| `skills/agterm-orchestrator/agents/openai.yaml` | Name, short text and default prompt for the Codex user interface |
| `.claude-plugin/plugin.json` | Plugin manifest for Claude Code |
| `.codex-plugin/plugin.json` | Plugin manifest for Codex |
| `version.txt` | The version of the plugin, for release-please |

## Requirements

agterm with `agtermctl`, Python 3.8 or later, `git`, revmux, `gh` (GitHub) or `glab` (GitLab) for the pull request and for squash merges, and `claude` or `codex`.

## Install

This plugin is part of the marketplace `vilinski` in the repository `vilinski/skills`.
The [README of the repository](../../README.md) gives the steps for Claude Code and Codex.

Claude Code:

```sh
claude plugin marketplace add \
  vilinski/skills
claude plugin install \
  agterm-orchestrator@vilinski
```

In Claude Code 2.1.275 or later, 1 step is sufficient:

```
/plugin install agterm-orchestrator --marketplace vilinski/skills
```

## Versions

The CI of the repository makes each new version from the commit messages.
[CONTRIBUTING.md](../../CONTRIBUTING.md) describes the steps.

## License

MIT, see `LICENSE`.
