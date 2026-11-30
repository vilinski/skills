# The /goal text for 1 issue

A skill cannot start `/goal` itself.
So this action makes the text, and the user pastes it into a new session.

## Steps

1. Read the issue file `docs/memory/issues/KEY.md`.
   If the file does not exist, tell the user and stop.
2. If the issue does not have `state = "open"`, tell the user and stop.
3. If the issue has 2 or more lines `Attempt:`, tell the user to run `analyze` first.
   The analysis splits the issue, or it gives the issue to the owner.
   Stop.
4. If the issue has `kind = "question"` and no valid decision, tell the user that the owner must decide first.
   Stop.
5. Count the runs of the loop with the command "Runs of the current loop" in `memory.md`.
   If the count is `max_runs` or more, tell the user that the loop reached its limit, and stop.
   If `docs/memory/refactor-loop.toml` does not exist, skip this step.
6. Take `BRANCH` from the arguments.
   Without it, use `refactor/KEY` for the first attempt and `refactor/KEY-2` for the second attempt.
   If a branch with this name exists, tell the user and stop.
7. Take `MAX_TURNS` from the arguments, or use `20`.
8. Copy the template below.
   Replace `<ISSUE>` with `KEY`, `<BRANCH>` with the branch name and `<MAX_TURNS>` with the number.
   Do not replace the placeholders in lower case.
   The `/goal` run fills them.
9. Count the characters of the text after `/goal `.
   If the count is 4,000 or more, tell the user and stop.
   `/goal` does not accept so long a text.
10. Show the text in 1 code block.
    Then tell the user the next steps:
    1. Open a new Claude Code session in auto mode, in the root of the repository, on the main branch.
    2. Paste the text.
    3. When the run stops, read its report.
       Review the branch, for example with `/code-review`.
    4. Merge the branch into the main branch before the next analysis.
    5. If you do not merge the branch, first copy its new issue files to the main branch and commit them.

## Template

```text
/goal Solve the issue `docs/memory/issues/<ISSUE>.md`.
Its TOML head gives the paths, the target, the test command and the lint command.
If `lint_command` is `none`, skip the lint command.
The goal is complete when the transcript shows that all of these conditions are true:
- The code has the target. All callers use the new implementation. You deleted the old implementation.
  The `git grep` output that you printed shows no use of the old implementation.
- Each test from the baseline still passes. You did not delete or weaken a test.
- The last commit sets `state = "solved"` in the issue file.
- After the last commit, the test command and the lint command exit 0, and you printed both outputs.
The goal is also complete after <MAX_TURNS> turns, even if the work is not done. Then write the report.

Start:
1. Print the issue file. If it does not have `state = "open"`, the goal is impossible. Say so and stop.
2. On the current branch, add the line `Attempt: <date>, <BRANCH>` at the end of the issue file. Commit it.
3. Make a git worktree on the new branch `<BRANCH>`. Do all work there.
4. In `docs/memory/`, read the areas, the 3 to 5 closest decisions and the open issues for the paths.
   Follow each valid decision. A valid decision can permit a change that a rule below forbids.
   A decision is valid when it has no line `Replaced by:` and no line `state = "superseded"`.
   For an issue with `kind = "question"`, the valid decision with the same key sets the target.
5. Run the test command and the lint command. Record the results as the baseline.
   If the test command fails before your change, the goal is impossible. Give its output in the report and stop.
6. If a behavior in the paths has no test, first write a test for the current behavior. Commit these tests separately.
7. If you cannot write such a test, the goal is impossible. Give the reason in the report and stop.

Rules:
- Change only these files: the files in the paths, the callers of the changed code and the tests for these files.
  You can also add files in `docs/memory/issues/`.
- Do the work in batches. Make one commit for each batch, with a Conventional Commits message.
- After each batch, make sure that all tests pass.
- When you add a new implementation, move all callers to it in the same run. Then delete the old implementation.
- Use the Deletion Test on each layer of abstraction. Keep a layer only if it hides complexity.
- Keep all current features, data formats and external contracts.
- Do not add an abstraction that no caller needs. Do not move a directory if the move adds no value.
- Do not merge two concepts with different meanings.
- Do not make the code less clear only to get fewer lines.
- If a change is a breaking change, needs a product decision or touches other files, do not make the change.
  Record the change at once as an issue: write a new file `docs/memory/issues/<key>.md` and commit it.
  The key is the branch name with `-` for `/`, a dot and a number from 1.
  Copy the TOML head of the issue of this run. Set `key`, `title`, `date` and `kind = "question"`.
  Set the other values for the new change. After the head, describe the change in simple English and why it needs the owner.
  Give 2 to 4 options with their effects, and recommend 1 with a reason. The last line is `Settled when: <condition>`.
  If an open issue already describes the change, do not record the change again.
- Do not change an issue file after its commit. The only exceptions are the line `Attempt:` and the line `state` of this run.
- Do not ask for permission to continue after a batch.
- Do not push and do not merge.

At the end, write a report with these items:
- The branch and the list of commits.
- The changes and the deleted code.
- The output of the test command and the lint command after the last commit.
- The key and the title of each new issue.
```
