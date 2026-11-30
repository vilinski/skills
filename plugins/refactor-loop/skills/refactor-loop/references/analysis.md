# Analysis

Find the big problems in the structure of the codebase.
Record each new problem as an issue.
Do not change the code.
`memory.md` gives the format of the files and the commands to search them.

## Limits

- Work on the main branch.
  If the current branch is another branch, stop and tell the user.
- Do not change, add or delete a file in the repository.
  There are 3 exceptions:
  - new files in `docs/memory/issues/`,
  - the line `state` of an issue file,
  - the file `docs/memory/refactor-loop.toml`, when it does not exist.
- Commit only these files.
  Do not make a branch or a worktree.
- Do not install a package.
  Do not start a database migration or a deployment.

You can read all files and run `git`, `grep`, the test command and the lint command.

## Principles

Use these 7 principles as criteria to find problems.
The principles are not tasks.

1. Single Source of Truth: each business rule, data definition, configuration and state has one authoritative source.
2. Canonical Implementation: each meaning has one implementation.
   Two implementations of the same meaning are a problem.
3. Deep Modules (John Ousterhout): a module hides its complexity behind a small, stable interface.
   Shallow modules and pass-through layers are a problem.
4. High Cohesion, Low Coupling: each module has one responsibility and one dependency direction.
   Circular dependencies, access across layers and shared mutable state are a problem.
5. Locality of Change: a change to one business concept touches one logical location.
6. Deletion over Accumulation: a new implementation replaces the old implementation completely.
   An old and a new implementation of the same thing that exist together for a long time are a problem.
7. Enforceable Architecture: the type system, the linter, contract tests or CI enforce the conventions.

Use the Deletion Test on each layer of abstraction.
Ask: "If I delete this layer, does the complexity disappear, or does it move to the callers?"
If the complexity disappears, the layer is a problem.

## Procedure

1. Read `AGENTS.md`, `CLAUDE.md`, the README and the build files.
   Find the test command and the lint command.
   If the project memory `docs/memory/` exists, also read its areas and decisions.
2. Read the loop settings in `docs/memory/refactor-loop.toml`.
   If the file does not exist, write it with the date of the day as `loop_start` and `max_runs = 10`.
   Tell the user.
3. Count the runs of the loop with the command "Runs of the current loop" in `memory.md`.
   If the count is `max_runs` or more, give the report with the first line `Result: limit reached`.
   Then stop.
4. Run the command "State, title and paths of each issue".
   Read the full file only for the open issues.
5. Run the test command and the lint command one time.
   Record the results as the baseline.
6. Find the 10 files with the most commits in the last 12 months:

   ```sh
   git log \
     --since="12 months ago" \
     --name-only \
     --format= \
     | sort \
     | uniq -c \
     | sort -rn \
     | head -10
   ```

7. Find the 10 files with the most bug fixes in the same time.
   The command finds the commits whose message starts with "fix", or names a bug or a repair.
   Also count a commit as a bug fix when its message describes a repair in other words:

   ```sh
   git log \
     --since="12 months ago" \
     -i \
     --grep='^fix' \
     --grep='bug' \
     --grep='repair' \
     --name-only \
     --format= \
     | sort \
     | uniq -c \
     | sort -rn \
     | head -10
   ```

8. In these files, look for duplicate logic, parallel implementations, circular dependencies and shallow modules.
   Also look for commits that touch many files.
9. Check each open issue with `kind = "problem"`.
   If the code does not have the problem any more, change its line `state = "open"` to `state = "solved"`.
10. Check each open issue with 2 or more lines `Attempt:`.
    If the issue has `kind = "question"`, do not split it.
    Put it into the list "Waits for the owner" of the report.
    Split each other such issue into 2 or more smaller issues with `kind = "problem"` and `parent = "<key>"`.
    Then set the old issue to `state = "split"`.
    If you cannot split the issue, put it into the list "Waits for the owner" of the report.
11. Keep a new problem only if all of these conditions are true:
    - At least 2 locations in the code show the problem.
      You can give their paths and line numbers.
    - At least 1 file of the problem is in the list from step 6 or step 7.
    - The problem has the size M or L.
    - The change deletes code, or it lets later commits touch fewer files.
    - No issue records the problem, in any state.
    - No valid decision rejects the change.
12. If more than 5 new problems meet the conditions, keep the 5 new problems with the highest cost.
    The cost of a problem is high when the code changes often, one commit touches many files, and the code has many bug fixes.
13. Write each new problem to a new issue file, as `memory.md` describes.
    Write a problem of size L as 2 or more issues of size S or M.
    Each part names the other parts in its text.
14. A run can solve an open issue with fewer than 2 lines `Attempt:`, if 1 of these is true:
    - The issue has `kind = "problem"`.
    - The issue has `kind = "question"`, and its valid decision accepts the change.

    For each such issue, find the tests for the area.
    If no test records the current behavior of the area, mark the issue "blocked: no baseline".
    Run the `test_command` of the issue, or use the result of step 5 when it is the same command.
    If the command fails, mark the issue "blocked: tests fail".
15. Commit the issue files and the loop settings that you added or changed, in 1 commit.
    Use the format of the commit messages of the repository.
16. Give the report.
    Then stop.
    Do not refactor the code.

## Report

Give the report in the conversation, in the language of the user.
Keep the lines `Result:` and `Runs:` in English.

1. The first line is `Result: no problem` or `Result: N problems`.
   N is the number of issues for a run.
   An issue for a run is an issue from step 14 without a mark "blocked: …".
   If N is 0, write `Result: no problem` and the reason in 1 to 3 sentences.
   This is a valid result.
2. The second line is `Runs: <count> of <max_runs>`, with the count from step 3.
3. List the issues for a run with their key, title and size.
   Put issues with a high cost and a small size first.
4. Recommend 1 issue for the next run.
   Give the reason in 1 sentence.
5. Write the list "Waits for the owner".
   It has each issue from step 10 that you did not split, and each issue with a mark "blocked: …".
   It also has each open issue with `kind = "question"` that has no valid decision.
6. Name the next step: `/refactor-loop goal <key>` for the recommended issue, or the items that wait for the owner.
