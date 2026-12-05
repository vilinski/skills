# dream

A skill for Claude Code and Codex.
With it, the agent learns from past sessions.
It reads what you typed and answered, finds the moments where you corrected the agent, and proposes changes to your setup: `CLAUDE.md`, `AGENTS.md`, memory, skills, hooks or the environment.
You approve or reject each change.

The skill reads Claude Code transcripts in `~/.claude/projects/`.
In Codex, it works only when Claude Code sessions are on the same computer.

## How it works

1. A Python script reads the turns since the last run, at most 7 days.
   It keeps only the turns that you typed and your answers on question pages.
   It removes prompts that programs wrote, the projects that you excluded, and secrets.
   It uses no model and no network.
2. An agent without write tools finds the corrections and the standing rules ("always", "never", "from now on").
3. It groups them over sessions.
   A problem needs 2 sessions or a standing rule; a single case goes to a watch list.
4. It reads your rules and memory, and chooses the smallest change: first the environment or a tool, then a hook, then an existing rule, and only then a new rule.
   It checks each fact before it shows the proposal.
5. You see 1 page with 1 question for each proposal.
6. The agent changes only what you approved.
7. It records your decisions and deletes the raw turns.

`/dream memory` checks all memory folders for duplicates, contradictions, stale facts, rules in the wrong folder, dead links and index errors.

## Calls

| Call | What it does |
|---|---|
| `/dream` | Review the new turns and propose changes |
| `/dream <project or topic>` | The same, for 1 project or with a topic focus |
| `/dream memory` | Consolidate the memory folders |

## Privacy

- The data of the skill is in `~/.claude/dream/`, a folder that only you can read.
- At the first run, the skill asks which projects it must never read, for example work projects.
- The analysis sends the extracted turns to the model of your session.
- The raw turns are deleted after each run.

## Cost

The analysis of 7 days cost 1.50 to 2.50 US dollars with Claude Opus 5.5, about 2.40 US dollars with Claude Fable 5.2, and about 0.70 US dollars with Claude Sonnet 5.5.
Sonnet found clearly fewer problems, so the analysis runs on the model of your session.
The script prints a cost estimate before the analysis starts.
Above your budget (`budget_usd` in `~/.claude/dream/config.json`, default 5 US dollars), the agent asks you first.

## Nightly extract (optional)

The script can run each night, so that the turns are ready when you start `/dream`.
It uses no model, so it costs nothing.
On macOS, a LaunchAgent can run this command:

```sh
python3 -I <directory of the skill>/scripts/extract.py --quiet
```

## Content

| Path | Content |
|---|---|
| `skills/dream/SKILL.md` | The calls, the data and the 7 steps |
| `skills/dream/references/analysis-task.md` | The task text for the analysis and the JSON that it returns |
| `skills/dream/references/memory-mode.md` | The steps of `/dream memory` |
| `skills/dream/references/design.md` | The design, the decisions and the measured cost |
| `skills/dream/scripts/extract.py` | The extract script, Python 3.9 or later, no other package |
| `skills/dream/scripts/test_extract.py` | The tests of the script: `python3 test_extract.py` |
| `skills/dream/agents/openai.yaml` | Name, short text and default prompt for the Codex user interface |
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
  dream@vilinski
```

In Claude Code 2.1.275 or later, 1 step is sufficient:

```
/plugin install dream --marketplace vilinski/skills
```

## Versions

The CI of the repository makes each new version from the commit messages.
[CONTRIBUTING.md](../../CONTRIBUTING.md) describes the steps.

## License

MIT, see `LICENSE`.
