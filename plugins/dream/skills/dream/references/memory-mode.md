# Mode "memory"

`/dream memory` consolidates the memory folders.
It reads no transcripts.

1. List the memory folders that have files: `find ~/.claude/projects -path '*/memory/*.md' -size +0`.
   Skip the folders of work projects (`exclude` in `config.json`) and the scratch folders of single sessions (names that contain `scratchpad` or `scratch-workspaces`), but name how many you skipped.
2. Give the folders to agents that cannot write files (a subagent of the type `Plan` in Claude Code, `codex exec --sandbox read-only` in Codex), about 40 files for each agent, in parallel.
   Each agent also reads `~/.claude/CLAUDE.md` and returns JSON with 1 item for each finding: `target`, `finding`, `kind`, `change`, `checked`.
   Kinds:
   - `duplicate`: the same rule in 2 places, or a memory that repeats `CLAUDE.md`. Keep the copy with the wider scope.
   - `conflict`: 2 rules that contradict each other. The newest statement of the user wins; name both dates.
   - `stale`: a fact that is no longer true (check it: the file, the command, the state), or a closed topic.
   - `scope`: a rule for all projects in a project memory, where it does not load. Propose `~/.claude/CLAUDE.md` or a skill.
   - `link`: a `[[name]]` link to a memory that does not exist.
   - `index`: a file that `MEMORY.md` does not list, or a line in `MEMORY.md` without a file.
3. Show the findings on 1 page, grouped by kind, as a multi-select question for each kind, as in step 5 of `SKILL.md`.
4. Apply what the user chose. Record each decision in `decisions.jsonl` with the key `memory:<file>`.

Memory folders load only in the sessions of their project.
A rule for all projects in the memory folder of the home folder loads only in sessions that start in the home folder.
Report such a rule as `scope`.
