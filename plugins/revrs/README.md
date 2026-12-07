# revrs

A skill for Claude Code and Codex.
With it, the agent runs a code review with the program [revrs](https://github.com/vilinski/revrs).
The agent writes the scope of a review round, runs the review, reads the findings, fixes them and reviews again.

The skill needs the program `revrs` on `PATH`.
It also needs `jq`, and the CLIs that the chosen profile starts: `claude`, and `codex` for a profile with a codex peer.
`revrs config` shows the roster of each profile.

To install revrs on macOS, or on Linux with Homebrew:

```sh
brew install \
  vilinski/tap/revrs
```

The [README of revrs](https://github.com/vilinski/revrs#install) gives the other ways.

## Content

| Path | Content |
|---|---|
| `skills/revrs/SKILL.md` | How the agent opens a round, runs revrs, reads the report, fixes and reviews again |
| `skills/revrs/agents/openai.yaml` | Name, short text and default prompt for the Codex user interface |
| `.claude-plugin/plugin.json` | Plugin manifest for Claude Code |
| `.codex-plugin/plugin.json` | Plugin manifest for Codex |
| `version.txt` | The version of the plugin, for release-please |

The source of `SKILL.md` is `skill/SKILL.md` in the repository of revrs.
After each release of revrs, its workflow `sync-skill` opens a pull request here when the skill changed.
Do not change the copy in this repository: change the source.

## Install

This plugin is part of the marketplace `vilinski` in the repository `vilinski/skills`.
The [README of the repository](../../README.md) gives the steps for Claude Code and Codex.

Claude Code:

```sh
claude plugin marketplace add \
  vilinski/skills
claude plugin install \
  revrs@vilinski
```

In Claude Code 2.1.275 or later, 1 step is sufficient:

```
/plugin install revrs --marketplace vilinski/skills
```

## License

MIT, see `LICENSE`.
