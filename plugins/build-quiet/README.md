# build-quiet

A skill for Claude Code and Codex.
With it, the agent runs builds, linters and tests with small output.
The output shows the errors and 1 summary line.
So the context of the agent stays small.

## Content

| Path | Content |
|---|---|
| `skills/build-quiet/SKILL.md` | The rules for all tools and the pattern for long commands |
| `skills/build-quiet/references/cargo.md` | Flags, filters and the smallest command for each question, for Rust |
| `skills/build-quiet/references/dotnet.md` | Flags, filters and the smallest command for each question, for C# and F# |
| `skills/build-quiet/agents/openai.yaml` | Name, short text and default prompt for the Codex user interface |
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
  build-quiet@vilinski
```

In Claude Code 2.1.275 or later, 1 step is sufficient:

```
/plugin install build-quiet --marketplace vilinski/skills
```

## License

MIT, see `LICENSE`.
