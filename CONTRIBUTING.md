# Contributing

This repository is a small marketplace with one maintainer. The text of a skill is a set of decisions about
words and sentences. For this reason, each contribution starts as an issue.

## Issues

Issues are welcome. Open an issue for one of these problems:

- A rule is wrong, unclear or too strict.
- An example breaks its own rule.
- A language reference does not have a rule or a term.
- The installation fails in Claude Code, Codex or claude.ai.

Give this information in the issue:

1. The file and the rule or the example.
2. The text before and after the change, if the issue is about words.
3. The reason: what goes wrong for the reader or for the agent.

## Pull requests

Open a pull request only after the maintainer agreed to it in an issue. A pull request without this agreement can
stay open with no review.

## Rules for the text of a skill

- Write the text after the skill `ste100`: [RULES.md](plugins/ste100/skills/ste100/RULES.md) and the reference
  of the language. Use the full level.
- Use neutral names in examples. Do not use the names of a company, a customer or an internal project.
- Put a rule for all languages into `RULES.md`. Put a rule for one language into the reference of that language.
- Keep `SKILL.md` short. Put details into `RULES.md` or into a reference.

## Commit messages and pull request titles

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

Each pull request is merged with squash. The title of the pull request becomes the commit message. Give the
title the same form as a commit message.

## Before you open a pull request

1. Run the checks:

   ```
   node \
     scripts/check.mjs
   claude plugin validate \
     .
   ```

2. Do not change a version, `version.txt`, `.release-please-manifest.json` or a `CHANGELOG.md`.
   release-please changes these files.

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

## Releases

This section is for the maintainer. The CI uses release-please.

When the CI is on, a release goes like this:

1. You push commits to `main`.
2. The CI opens or updates one release pull request for each changed plugin. The pull request sets
   the new version of that plugin in both `plugin.json` files, in `version.txt` and in
   `.release-please-manifest.json`. It adds the changes to the plugin's `CHANGELOG.md`.
3. You read a release pull request and merge it. Only that plugin is published, and nothing is
   published before this step. Leave the pull request of a plugin open to hold its release back. The CI rebuilds every open release
   pull request on each push to `main`, so a merge of one does not leave the others in conflict.
4. The CI makes the tag `<plugin>-v<version>` and a GitHub release. It attaches the zip file of each skill to
   the release.
5. Claude Code and Codex get the new version at the next update of the marketplace.

### Turn the CI on or off

The CI is on. Each job in `.github/workflows/release.yml` runs only when the repository variable
`CI_ENABLED` is `true`. The first release, `ste100-v1.0.0`, was made by hand. It is the start point for
release-please.

To turn the CI on in a new copy of this repository:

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

## License

A contribution to this repository is under the MIT license of the repository. See `LICENSE`.
