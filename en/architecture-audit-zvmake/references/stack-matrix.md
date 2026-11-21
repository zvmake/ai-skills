# Stack Matrix of Audit Tools and Constructs

Used in Step 2 (identifying the stack from root manifests) and by subagents in Steps 3–4 when inspecting coverage configurations, measurement providers, suppression pragma searches, and layer-boundary enforcement in the project's specific ecosystem.

---

## 1. Coverage Measurement, Explicit Denominators, and Suppression Pragmas (`ignore` Census)

| Ecosystem | Typical Runner & Coverage Tool | How Full Production Denominator & `branches` Are Configured | Common Provider & Compiler-Artifact Pitfalls | Exhaustive `grep` Patterns for Coverage Suppression Pragmas in Code |
|---|---|---|---|---|
| **JavaScript / TypeScript** | `Jest`, `Vitest`, `Node test runner`, `c8` / `nyc` | Explicit `collectCoverageFrom` / `coverage.include` + `all: true`; ban hidden `coveragePathIgnorePatterns`; all 4 metrics (`statements`, `branches`, `functions`, `lines`); exclude `*.spec.*`/`*.test.*` | With `emitDecoratorMetadata`, phantom `design:paramtypes` branches are fixed via explicit `coverageProvider: 'v8'` (and `'babel'`/istanbul for TS/UI without metadata), never by excluding files; in `Node --experimental-test-coverage`, unimported files drop out unless explicitly included | `istanbul ignore`, `v8 ignore`, `c8 ignore`, `node:coverage disable`, `node:coverage ignore` |
| **Python** | `pytest` + `coverage.py` (`pytest-cov`) | `[tool.coverage.run] source = ["<pkg>"]` and `branch = true` (or `--cov=<pkg> --cov-branch`); `omit` lists only tests, migrations, and bootstrap entrypoint, **never** excluding `schemas/`/`dto/` with `Pydantic` validators | Without `source = [...]`, unimported modules (workers, CLI) drop out of the report completely; `branch = false` hides half-covered `if/else` conditions; on Python 3.12+, account for `sys.monitoring` vs. C-tracer mode when rebaselining | `pragma:\s*no\s*cover`, `pragma:\s*no\s*branch` |
| **Go** | `go test -cover` | Require `-coverpkg=./...` (otherwise coverage is counted only inside each test's own package, ignoring cross-package calls); generated `*.pb.go` / `mock_*.go` are filtered from `cover.out` via a closed list | Standard `go test -cover` tracks statement blocks (`statements`), not individual boolean sub-expressions inside a single `if`; `-covermode=atomic` is mandatory when running with `-race` and goroutines | No built-in pragma exists — check CI scripts for custom `cover.out` filters and code comments like `coverage:ignore` / `nocover` |
| **Java / Kotlin** | `JUnit 5` + `JaCoCo` / `Kover` | `JaCoCo` `check` enforcing `INSTRUCTION` and `BRANCH` rules (with an exact `MISSEDCOUNT` budget for documented unreachable code); exclude only generated classes, `Application.main`, and logic-free config beans | In `Kotlin`, the compiler emits synthetic bytecode branches for `data class`, `coroutines`, and `null` checks — prefer `Kover` or an up-to-date `JaCoCo` with compiler-artifact filtering rather than excluding domain classes | `@Generated`, `@ExcludeFromJacocoGeneratedReport`, `// coverage:ignore` |
| **.NET (C#)** | `xUnit` / `NUnit` + `Coverlet` | `Include` production assemblies, `ExcludeByFile` only EF migrations and auto-generated code (`*.g.cs`), enforce both `line` and `branch` (`ThresholdType = line,branch`) | Async state machines and auto-properties produce phantom branches when instrumentation is misconfigured — fix via `Coverlet` settings (`ExcludeByAttribute` for `CompilerGenerated`), not by excluding services | `ExcludeFromCodeCoverage` |
| **Rust** | `cargo-llvm-cov` / `tarpaulin` | `cargo llvm-cov --workspace --all-targets` using `--ignore-filename-regex` strictly for tests/benchmarks/generated code; export `--json` and enforce `--fail-under-lines` / `--fail-under-regions` | Macros (`derive`, procedural macros) and panic unwinding paths can emit synthetic regions — verify against the region report without excluding entire modules | `coverage\(off\)`, `tarpaulin::skip`, `LCOV_EXCL_` |
| **PHP** | `PHPUnit` + `PCOV` / `Xdebug` | `<source><include>` in `phpunit.xml` covering the entire `src/`/`app/` tree without excluding `Requests`/`DTO` classes containing validation rules | `PCOV` measures line coverage only, whereas full `branch`/`path` analysis in `PHPUnit` requires `Xdebug` mode — switching drivers constitutes a `rebaseline` | `@codeCoverageIgnore`, `@codeCoverageIgnoreStart` |
| **Ruby** | `RSpec` / `Minitest` + `SimpleCov` | Call `SimpleCov.start` at the very top of `spec_helper.rb` **before** requiring application files + `track_files '{app,lib}/**/*.rb'` and `enable_coverage :branch` | Without `track_files`, classes and workers never loaded by tests are completely absent from the denominator | `#\s*:nocov:` |

**Search patterns for disabled and focused tests (`skip` / `only` census in Step 4):**
- `JS/TS`: `\.(skip|only|todo)\b`, `\b(xit|xdescribe|fit|fdescribe)\b`, `test\.fixme\b`
- `Python`: `pytest\.mark\.(skip|skipif|xfail)`, `@unittest\.skip`
- `Go` / `JVM` / `.NET` / `Rust` / `PHP` / `Ruby`: `t\.Skip`, `@Disabled`, `@Ignore`, `Skip\s*=`, `#\[ignore`, `markTestSkipped`, `\bxit\b|\bxcontext\b`

---

## 2. Analyzer Suppressions, Type Bypasses, and Layer-Boundary Enforcement

| Ecosystem | Type & Linter Suppression Markers (Technical Debt, Axis 5.1) | Automated Module & Layer Boundary Tools (Axis 3.1) | Safe `read-only` Static Checks (Run Once in Step 4 Measurement Stream) |
|---|---|---|---|
| **JS / TS** | `as any`, `: any`, `@ts-ignore`, `@ts-expect-error`, `@ts-nocheck`, `eslint-disable` | `@nx/enforce-module-boundaries`, `eslint-plugin-boundaries`, `dependency-cruiser`, `import/no-cycle` | `tsc --noEmit`, `eslint`, `npm audit --omit=dev` (or project's built-in audit script) |
| **Python** | `# type: ignore`, `typing.Any`, `# noqa`, `# pylint: disable` | `import-linter`, `tach`, `ruff` import rules | `mypy` / `pyright`, `ruff check`, `pip-audit` |
| **Go** | `//nolint`, unnecessary `interface{}` / `any`, `unsafe.Pointer` | Built-in `internal/` visibility, `depguard` (`golangci-lint`), compiler cycle ban | `go vet ./...`, `golangci-lint run`, `govulncheck ./...` |
| **Java / Kotlin** | `@SuppressWarnings`, `@Suppress`, raw generic types | `ArchUnit`, `Maven`/`Gradle` modules, `Java Platform Module System` | `mvn test-compile` / `gradle check -x test`, `SpotBugs` / `detekt` |
| **.NET (C#)** | `#pragma warning disable`, `[SuppressMessage]`, `dynamic`, `!` (`null-forgiving`) | `NetArchTest`, `ArchUnitNET`, separate `.csproj` assemblies without reverse `ProjectReference` | `dotnet build --no-Incremental`, `dotnet list package --vulnerable` |
| **Rust** | `#[allow(...)]`, `unsafe { ... }`, `.unwrap()` / `.expect(...)` in production handlers | Workspace crate boundaries in `Cargo.toml`, `pub(crate)` / `pub(super)` visibility | `cargo check --workspace`, `cargo clippy --workspace`, `cargo audit` |
| **PHP** | `@phpstan-ignore`, `@psalm-suppress`, `@` (error suppression operator) | `Deptrac`, `PHPStan` / `Psalm` architecture rules | `phpstan analyse`, `composer audit` |
| **Ruby** | `# rubocop:disable`, `send(...)` calling private methods on foreign objects | `Packwerk`, `rubocop` dependency rules | `bundle exec rubocop`, `bundle audit` |
