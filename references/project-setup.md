# Minimal project-level optimization

Use the global `token-optimization` skill for portable behavior. Add project-specific instructions only when they prevent repeated discovery or costly mistakes; avoid copying the global policy into every repository.

## Decide from the repository, not assumptions

1. Inspect only top-level manifests and existing agent instructions (e.g. `pyproject.toml`, `package.json` plus its lockfile, `go.mod`, `Cargo.toml`, `.sln`/`.csproj`).
2. Extend existing `AGENTS.md`/project guidance instead of creating competing files. Do not install dependencies or run setup scripts just to optimize tokens.
3. Record only stable facts: canonical test/lint/build commands, generated/vendor paths to skip, high-value architecture entry points, and risky operations requiring confirmation.
4. Derive package-manager commands from the lockfile, and test commands from scripts/config actually present. If unclear, omit rather than invent a command.
5. Keep large references external and load them only for relevant tasks. Prefer links/path pointers over copied docs.

## Common starting points (verify in project)

| Detected files | Candidate narrow commands | Avoid assuming |
|---|---|---|
| `pyproject.toml` | project-defined test/lint/type-check scripts; `python -m pytest` only if pytest is configured | that pytest, uv, or ruff is installed |
| `package.json` + lockfile | package manager from lockfile; selected scripts from `scripts` | that `npm test` or a specific package manager is valid |
| `go.mod` | `go test ./...`; `gofmt` on changed Go files | that every package test is cheap or offline |
| `Cargo.toml` | `cargo test`; `cargo fmt --check` | that network/dependency fetching is allowed |
| `.sln` / `.csproj` | solution/project-scoped `dotnet test` or `dotnet format --verify-no-changes` where configured | that SDK/target frameworks are installed |

These are candidate patterns, not universal instructions. Prefer test selection and quiet/summary options supported by the tool. Preserve failing diagnostics and exact test status.

## Task-specific rules

- Code: search paths/symbols first; inspect affected ranges; run the narrowest relevant checks, then broader tests if risk warrants.
- Documentation: search exact headings/terms; edit relevant sections; check links/format without rereading unrelated docs.
- Data: project only needed columns/rows; aggregate deterministically before asking a model to summarize.
- Large monorepo: map ownership and package boundaries once; refresh only changed areas.

Rationale: reducing boilerplate instructions and selecting context usually has lower risk than lossy compression. This is a practical recommendation, not a measured universal ranking; validate against task success.

