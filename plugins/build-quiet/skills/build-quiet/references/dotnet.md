# dotnet

## Each command

```sh
export DOTNET_NOLOGO=1 DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_CLI_UI_LANGUAGE=en
```

`DOTNET_CLI_UI_LANGUAGE=en` gives English messages on a computer with another language.
English messages are easier to search.

Add `-tl:off`.
The terminal logger writes live progress lines.

## Build

`dotnet build` adds `-consoleloggerparameters:Summary` after your options.
For this reason, `NoSummary` has no effect with `dotnet build`, and the summary shows each error 1 more time.
Use `dotnet msbuild -restore`:

```sh
dotnet msbuild -restore -v:q -tl:off "-clp:NoSummary;ErrorsOnly"
```

| Result | Output |
|---|---|
| The build is correct | No line, exit code 0 |
| The build has 1 error | 1 line for each error, exit code 1 |

Add `-p:GenerateFullPaths=false` for shorter paths in the messages.
Add `-p:TreatWarningsAsErrors=true` when the gate of the project needs it.

Put `-clp:...` in quotes.
Without quotes, the shell reads `;` as the end of the command.

## Tests

```sh
dotnet test --no-restore -v q -tl:off --logger "console;verbosity=quiet"
```

This gives the names of the failed tests and 1 summary line, for example:

```
[xUnit.net 00:00:00.56]     MyTests.Parser.Bad [FAIL]
Failed!  - Failed:     1, Passed:     1, Skipped:     0, Total:     2, Duration: 53 ms - MyTests.dll (net11.0)
```

Without these options, each failed test also writes its message and its full stack trace.

1 failed test with its message:

```sh
dotnet test --no-restore -tl:off \
  --filter "FullyQualifiedName~Parser.Bad" \
  --logger "console;verbosity=normal" 2>&1 | tail -30
```

## The smallest command for the question

| Question | Command |
|---|---|
| Does 1 project compile? | `dotnet msbuild -restore path/To.csproj ...` |
| Do the tests of 1 project pass? | `dotnet test path/To.Tests.csproj ...` |
| Does all pass (gate)? | `dotnet test` for the solution, only before a report or a commit |
| Is the format correct? | `dotnet format --verify-no-changes -v q` |
