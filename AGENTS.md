# Instructions for agents

- Read `CONTRIBUTING.md` before you change a file. It gives the layout, the checks and the commit format.
- Write text for people after the skill `ste100`: `plugins/ste100/skills/ste100/RULES.md` and the reference of
  the reader's language. Use the full level for files in this repository.
- Use a conventional commit for each commit message and for each pull request title. A change to the text of a
  skill is a `fix` or a `feat`, not `docs`.
- Do not change a version or a `CHANGELOG.md`. release-please changes them.
- Before each commit, run the checks:

  ```
  node \
    scripts/check.mjs
  claude plugin validate \
    .
  ```
