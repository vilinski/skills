# skills

Agent skills for Claude Code and Codex. This repository is a plugin marketplace for both tools. The name of
the marketplace is `vilinski`.

## Plugins

| Plugin | Content |
|---|---|
| [`ste100`](plugins/ste100/README.md) | Controlled, simple technical language after ASD-STE100 for English, German and Russian |
| [`agterm-orchestrator`](plugins/agterm-orchestrator/README.md) | Run several coding agents in parallel in agterm: one worker session per task, in its own git worktree, with a revmux review before the pull request |
| [`build-quiet`](plugins/build-quiet/README.md) | Builds, lints and tests with small output: flags and filters for cargo and dotnet |
| [`dream`](plugins/dream/README.md) | Learn from past sessions: find your corrections, propose setup changes for your approval, and consolidate memory |
| [`revrs`](plugins/revrs/README.md) | Run a multi-agent code review with the [revrs](https://github.com/vilinski/revrs) program, fix what it finds and review again |
| [`nitpickrs`](plugins/nitpickrs/README.md) | Ask the user a question or get notes on a markdown plan in an agterm or ngterm overlay with the [nitpickrs](https://github.com/vilinski/nitpickrs) program |
| [`refactor-loop`](plugins/refactor-loop/README.md) | Find the big structural problems of a codebase, record them as issues in the repository, and solve one issue in each `/goal` run |

## Install for Claude Code and Codex with one command

The [skills CLI](https://github.com/vercel-labs/skills) installs a skill one time for several agents. It puts
the skill into `~/.agents/skills/ste100` and makes a symlink to it in `~/.claude/skills/`. Codex reads
`~/.agents/skills/` directly and needs no symlink.

```
npx skills add \
  vilinski/skills \
  --skill ste100 \
  --global \
  --agent claude-code \
  --agent codex \
  --yes
```

To get a new version:

```
npx skills \
  update
```

Use one method on one computer: the skills CLI or the plugins. Two methods give two copies of the skill.

## Install as a plugin

Claude Code:

```
claude plugin marketplace add \
  vilinski/skills
claude plugin install \
  ste100@vilinski
```

Codex:

```
codex plugin marketplace add \
  vilinski/skills
codex plugin add \
  ste100@vilinski
```

To get a new version, update the marketplace:

```
claude plugin marketplace update \
  vilinski
codex plugin marketplace upgrade
```

## Install in claude.ai

Download the zip file of the skill from the latest
[release of the plugin](https://github.com/vilinski/skills/releases), for example `ste100-1.0.0.zip` in `ste100-v1.0.0`.
Upload the zip file in the skill settings.

## Contribute

Issues are welcome. Pull requests need an agreement in an issue first. [CONTRIBUTING.md](CONTRIBUTING.md) gives
the rules.

## License

MIT, see `LICENSE`.
