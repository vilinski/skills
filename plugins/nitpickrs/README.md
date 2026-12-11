# nitpickrs

A skill for Claude Code and Codex.
With it, the agent asks the user a question, or gets the notes of the user on a markdown plan, with the program [nitpickrs](https://github.com/vilinski/nitpickrs).
The program shows a page in the overlay of the terminal agterm or ngterm and prints the answer as compact JSON.

The skill needs the program `nitpickrs` on `PATH` and a session in agterm or ngterm.

To install nitpickrs, you need the Rust toolchain:

```sh
cargo install \
  --git https://github.com/vilinski/nitpickrs \
  --tag v0.2.0
```

## Content

| Path | Content |
|---|---|
| `skills/nitpickrs/SKILL.md` | How the agent writes a question file, starts a plan review and reads the result |
| `skills/nitpickrs/agents/openai.yaml` | Name, short text and default prompt for the Codex user interface |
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
  nitpickrs@vilinski
```

In Claude Code 2.1.275 or later, 1 step is sufficient:

```
/plugin install nitpickrs --marketplace vilinski/skills
```

## License

MIT, see `LICENSE`.
