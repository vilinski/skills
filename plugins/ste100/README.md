# ste100

A writing skill for Claude Code and Codex. The agent writes and reviews text for people in controlled, simple
technical language after ASD-STE100 (Simplified Technical English). One rule set applies to English, German and
Russian.

ASD-STE100 is a specification of ASD, the AeroSpace, Security and Defence Industries Association of Europe. This
package has no connection to ASD, and ASD does not endorse it. The German and Russian rules are an adaptation,
not an official standard.

## Content

| Path | Content |
|---|---|
| `skills/ste100/SKILL.md` | When the skill applies, how to use it, the two levels of strictness |
| `skills/ste100/RULES.md` | The 24 core rules and the check list for all three languages |
| `skills/ste100/references/` | One file for each language: `en.md`, `de.md`, `ru.md` |
| `skills/ste100/agents/openai.yaml` | Name, short text and default prompt for the Codex user interface |
| `.claude-plugin/plugin.json` | Plugin manifest for Claude Code |
| `.codex-plugin/plugin.json` | Plugin manifest for Codex |
| `version.txt` | The version of the plugin, for release-please |

## Install

This plugin is part of the marketplace `vilinski-skills` in the repository `vilinski/skills`. The
[README of the repository](../../README.md) gives the steps for Claude Code, Codex and claude.ai.

In Claude Code 2.1.275 or later, one command in the chat adds the marketplace and installs the plugin:

```text
/plugin install ste100 --marketplace vilinski/skills
```

If the skill is also in `~/.claude/skills` or `~/.agents/skills`, remove that copy. Two copies with the same
name confuse the agent.

## Apply the rules to each answer

The skill starts when the agent writes documentation, a specification, UI text or a question, or when the user
asks for simple text. To apply the rules to each answer in a conversation too, add one line to `AGENTS.md`
(Codex) or `CLAUDE.md` (Claude Code). The line can go into the project file or into the global file of the user:

```text
Write text for people after the skill `ste100`: read its `RULES.md` and the reference of the reader's
language. In a conversation, use the soft level.
```

## Versions

The CI of the repository makes each new version from the commit messages. The
[README of the repository](../../README.md) describes the steps. `CHANGELOG.md` lists the changes.

## License

MIT, see `LICENSE`.
