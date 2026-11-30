# skills

Agent skills for Claude Code and Codex. This repository is a plugin marketplace for both tools. The name of
the marketplace is `vilinski`.

## Plugins

| Plugin | Content |
|---|---|
| [`ste100`](plugins/ste100/README.md) | Controlled, simple technical language after ASD-STE100 for English, German and Russian |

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

Download the zip file of the skill from the GitHub release of the plugin, for example `ste100-v1.0.1`. Upload
the zip file in the skill settings. Before the first release, clone this repository and make the zip file. The
script writes it to `dist/`:

```
scripts/build-zip.sh \
  plugins/ste100
```

## Contribute

Issues are welcome. Pull requests need an agreement in an issue first. [CONTRIBUTING.md](CONTRIBUTING.md) gives
the rules.

## License

MIT, see `LICENSE`.
