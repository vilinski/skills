# cargo

## Each command

```sh
CARGO_TERM_COLOR=never CARGO_TERM_PROGRESS_WHEN=never cargo ...
```

Shell state does not stay between 2 tool calls.
Set the variables in each call.

Add `-q` and `--message-format short` to `build`, `check`, `clippy` and `test`.
`-q` removes the `Compiling` lines.
`--message-format short` gives 1 line for each message: `file:line:col: error[E0308]: ...`.

## The smallest command for the question

| Question | Command |
|---|---|
| Does it compile? | `cargo check -p CRATE`, not `build` |
| Are the lints clean? | `cargo clippy -p CRATE --all-targets -- -D warnings` |
| Does 1 test pass? | `cargo test -p CRATE NAME_PART` |
| Do the tests of 1 crate pass? | `cargo test -p CRATE` |
| Does all pass (gate)? | `cargo test --workspace`, only before a report or a commit |
| Is the format correct? | `cargo fmt --all -- --check` |

In a workspace, `cargo fmt --check` without `--all` fails.

## Read the summary

Tests: 1 line with the sum of all test binaries, and the names of the failed tests.

```sh
CARGO_TERM_COLOR=never cargo test --workspace -q 2>&1 \
  | grep -E '^test result|FAILED|failed|panicked' \
  | awk '/^test result/{p+=$4;f+=$6;i+=$8} !/^test result/{print} END{print "passed",p,"failed",f,"ignored",i}'
```

Build, check or clippy: only the errors, at most 40 lines.

```sh
CARGO_TERM_COLOR=never CARGO_TERM_PROGRESS_WHEN=never \
  cargo clippy --workspace --all-targets --message-format short -q -- -D warnings 2>&1 \
  | head -40
```

1 failed test with its output:

```sh
cargo test -p CRATE NAME -- --nocapture 2>&1 | tail -40
```

## Long commands

```sh
cargo install --path . --locked --force > "${TMPDIR:-/tmp}/install.out" 2>&1
echo "exit $?"
tail -3 "${TMPDIR:-/tmp}/install.out"
```

## Habits that cost tokens

- `cargo build` only to check the types.
  Use `cargo check`.
- `cargo test` without `-p` while you change 1 crate.
- `cargo clean` and a full build.
  Do this only when the user asks for it.
- The full `Cargo.lock` or `cargo tree`.
  Use `cargo tree -p CRATE -d` for duplicates or `cargo tree -i DEP` for 1 dependency.

## Known problems

- An empty folder `crates/<name>/` of a removed crate stops cargo with `failed to load manifest for workspace member`.
  Remove the empty folder.
- `--message-format short` does not show the long text of an error code.
  Run `rustc --explain E0308` only when the short line is not sufficient.
