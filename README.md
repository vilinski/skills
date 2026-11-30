# skills

Agent skills for Claude Code and Codex. This repository is a plugin marketplace for both tools. The name of
the marketplace is `vilinski`.

## Plugins

| Plugin | Content |
|---|---|
| [`ste100`](plugins/ste100/README.md) | Controlled, simple technical language after ASD-STE100 for English, German and Russian |

## Install

The repository is private. Git must have access to it, for example through `gh auth login`.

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

claude.ai: download the zip file of the skill from the GitHub release of the plugin, for example
`ste100-v1.0.1`. Upload the zip file in the skill settings. Before the first release, make the zip file on your
computer. The script writes it to `dist/`:

```
scripts/build-zip.sh \
  plugins/ste100
```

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

Use one method on one computer: the plugins or the skills CLI. Two methods give two copies of the skill.

## Update the plugins

To get a new version, update the marketplace:

```
claude plugin marketplace update \
  vilinski
codex plugin marketplace upgrade
```

## Layout

| Path | Content |
|---|---|
| `plugins/<name>/` | One plugin: manifests for Claude Code and Codex, `skills/`, `README.md`, `CHANGELOG.md`, `version.txt` |
| `.claude-plugin/marketplace.json` | The marketplace for Claude Code |
| `.agents/plugins/marketplace.json` | The marketplace for Codex |
| `release-please-config.json` | The configuration of release-please: one package for each plugin |
| `.release-please-manifest.json` | The current version of each plugin |
| `scripts/check.mjs` | Checks names, versions, marketplace entries and skill frontmatter |
| `scripts/build-zip.sh` | Makes the zip file of each skill of a plugin |
| `.github/workflows/release.yml` | The CI: check, version, publish |

## Versions and releases

The CI uses [release-please](https://github.com/googleapis/release-please). release-please reads the commit
messages. Write each commit message as a conventional commit:

| Commit message | Result |
|---|---|
| `fix(ste100): ...` | New patch version, for example 1.0.0 to 1.0.1 |
| `feat(ste100): ...` | New minor version, for example 1.0.0 to 1.1.0 |
| `feat(ste100)!: ...` or the footer `BREAKING CHANGE: ...` | New major version, for example 1.0.0 to 2.0.0 |
| `docs: ...`, `chore: ...`, `ci: ...` | No new version |

release-please finds the plugin of a commit from the changed files. The scope in the parentheses is only for
the reader. The text of a skill controls the agent. For a change to that text, use `fix` or `feat`, not
`docs`.

When the CI is on, a release goes like this:

1. You push commits to `main`.
2. The CI opens or updates one release pull request. The pull request sets the new version in both
   `plugin.json` files, in `version.txt` and in `.release-please-manifest.json`. It adds the changes to
   `CHANGELOG.md`.
3. You read the release pull request and merge it. Nothing is published before this step.
4. The CI makes the tag `<plugin>-v<version>` and a GitHub release. It attaches the zip file of each skill to
   the release.
5. Claude Code and Codex get the new version at the next update of the marketplace.

## Turn on the CI

The CI is off. Each job in `.github/workflows/release.yml` runs only when the repository variable
`CI_ENABLED` is `true`. This variable does not exist yet. When you push, GitHub shows a run with all jobs
skipped.

1. Let GitHub Actions open pull requests. release-please needs this for the release pull request.

   ```
   gh api \
     --method PUT \
     repos/vilinski/skills/actions/permissions/workflow \
     -f default_workflow_permissions=read \
     -F can_approve_pull_request_reviews=true
   ```

2. Set the variable.

   ```
   gh variable set \
     CI_ENABLED \
     --body true \
     --repo vilinski/skills
   ```

3. Start the CI one time. A push to `main` also starts it.

   ```
   gh workflow run \
     release.yml \
     --repo vilinski/skills
   ```

To turn the CI off again, delete the variable:

```
gh variable delete \
  CI_ENABLED \
  --repo vilinski/skills
```

## Add a plugin

1. Make the directory `plugins/<name>/` with the same layout as `plugins/ste100/`.
2. Add an entry to both marketplace files. Do not put `version` into an entry; `plugin.json` holds it.
3. Add the package to `release-please-config.json` and its version to `.release-please-manifest.json`.
4. Run the checks.

   ```
   node \
     scripts/check.mjs
   claude plugin validate \
     .
   ```

## License

MIT, see `LICENSE`.
