---
name: build-quiet
description: Use each time you run a build, a linter or tests, for example cargo build, cargo clippy, cargo test, dotnet build or dotnet test. Gives the flags and filters that cut the output to the errors and 1 summary line, and says which command answers which question. Also use it before you give the user a long command to run with "!".
---

# Builds and tests with small output

A build or a test run writes much text: progress, 1 line for each compiled package, colour codes, long messages, the same error 2 times.
Each line goes into the context.
Ask the tool for less text, and read less of it.

## Rules for each tool

1. Switch off colour and progress.
2. Ask for 1 line for each error.
3. Run the smallest command that answers the question.
   Use the full gate only before a report or a commit.
4. Send the output of a long command to a file.
   Read the exit code and only the lines that you need.
5. When a command fails, read the first error and fix it.
   Do not run the same command again with more output.
6. A command that you give the user to run with `!` also puts its full output into the context.
   Give it the same form: output to a file, then the exit code and the last lines.

The pattern for each long command:

```sh
out="${TMPDIR:-/tmp}/build.out"
<command> > "$out" 2>&1
echo "exit $?"
tail -5 "$out"
```

In an agent harness, run a long command in the background.
Read the file when the notification comes.
Do not poll.

## Tools

| Tool | Reference |
|---|---|
| `cargo` (Rust) | [references/cargo.md](references/cargo.md) |
| `dotnet` (C#, F#) | [references/dotnet.md](references/dotnet.md) |

For another tool, use the rules above.
Look in its help for options like `--quiet`, `--no-color` and a short message format.
