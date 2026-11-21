# Matrix of Stack-Specific Constructs for Code Review

Reference guide for mapping the universal checklist items in `SKILL.md` to constructs of a specific language and framework. The tech stack is identified at Step 1 from manifests (`package.json`, `pyproject.toml` / `requirements.txt`, `pom.xml` / `build.gradle(.kts)`, `*.csproj` / `*.sln`, `go.mod`, `Cargo.toml`, `composer.json`, `Gemfile`) and the file extensions of modified files.

The lists below are representative examples rather than exhaustive catalogs. If a project uses a different tool (linter, test framework, DI container), identify it from configurations and manifests and apply the same verification principle.

---

## 1. Suppression Directives (Compiler / Typechecker / Linter / Coverage / Formatter)

Modifying such a directive **alters verification tool behavior** and is not "just a comment". The `comment-only` exception does not apply to them; every new suppression requires justification in code or in the requirements.

| Ecosystem | Example Directives |
|---|---|
| JavaScript / TypeScript | `@ts-ignore`, `@ts-expect-error`, `@ts-nocheck`, `eslint-disable*`, `biome-ignore`, `istanbul ignore`, `c8 ignore`, `v8 ignore`, `prettier-ignore` |
| Python | `# type: ignore`, `# pyright: ignore`, `# noqa`, `# pylint: disable=...`, `# pragma: no cover`, `# fmt: off` / `# fmt: skip` |
| Java / Kotlin | `@SuppressWarnings(...)`, `@Suppress(...)`, `// NOSONAR`, `@Generated` annotations (JaCoCo coverage exclusion) |
| .NET (C#) | `#pragma warning disable`, `#nullable disable`, `[SuppressMessage(...)]`, `[ExcludeFromCodeCoverage]` |
| Go | `//nolint`, `//lint:ignore` |
| Rust | `#[allow(...)]`, `#[expect(...)]`, `#[rustfmt::skip]` |
| PHP | `@phpstan-ignore*`, `@psalm-suppress`, `@codeCoverageIgnore*`, `phpcs:ignore` / `phpcs:disable`, error suppression operator `@` |
| Ruby | `# rubocop:disable ...`, `# :nocov:`, Sorbet sigils `# typed: ...` |

## 2. Semantic Comments (Comments Affecting Build or Execution)

Changes to these constructs do not qualify as `comment-only`:

| Ecosystem | Constructs |
|---|---|
| JavaScript / TypeScript | JSDoc types in `.js` when `checkJs` is enabled; triple-slash directives `/// <reference ... />`; bundler magic comments (for example, `/* webpackChunkName: ... */`) |
| Python | type comments (`# type: List[int]`); `doctest` examples in docstrings when `doctest` runs in the project; encoding declaration `# -*- coding: ... -*-` |
| Java / Kotlin | Javadoc `@deprecated` tag (processed by the Java compiler); tags processed by project code generators |
| .NET (C#) | XML-doc when `GenerateDocumentationFile` and `TreatWarningsAsErrors` are enabled (errors break the build); preprocessor directives `#if` / `#define` — not comments, but compilation changes |
| Go | `//go:build`, `//go:generate`, `//go:embed`, `//go:linkname`, `// Output:` in `Example*` functions (verified by `go test`) |
| Rust | code examples in `///` and `//!` are compiled and executed as doc-tests (`cargo test`) |
| PHP | docblock annotations read at runtime or by tooling (Doctrine `@ORM\...`, `@Route`, PHPStan/Psalm types `@var`, `@param`, `@return`) |
| Ruby | magic comments `# frozen_string_literal: true`, `# encoding: ...` |

## 3. Test File Conventions (for the `test-only` Exception)

| Ecosystem | Typical Locations and Naming |
|---|---|
| JavaScript / TypeScript | `*.spec.*`, `*.test.*`, `*.e2e-spec.*`, `*.e2e.*`, `*.cy.*`, `__tests__/`, `__mocks__/`, `__snapshots__/`, fixture directories |
| Python | `test_*.py`, `*_test.py`, `tests/`, `conftest.py` |
| Java / Kotlin | `src/test/**`, `src/testFixtures/**`, `*Test`, `*Tests`, `*IT` |
| .NET (C#) | test projects `*.Tests` / `*.UnitTests` / `*.IntegrationTests`, `*Tests.cs` |
| Go | `*_test.go`, `testdata/` |
| Rust | `tests/`, `benches/`; **note:** `#[cfg(test)] mod tests` modules are embedded inside production files — editing such a file does not make it a test file; verify that only the test module changed |
| PHP | `tests/`, `*Test.php` |
| Ruby | `spec/**/*_spec.rb`, `test/**/*_test.rb`, `spec/factories/`, `spec/support/` |

General caveats: test helpers, fixtures, and test runner configurations that are imported into the production build or affect CI gates (coverage thresholds, test run exclusions) do not qualify as `test-only`.

## 4. Type-System Bypasses and Unsafe Constructs

| Ecosystem | What to Look For |
|---|---|
| JavaScript / TypeScript | `any`, `as unknown as T`, double/unjustified `as` casts, non-null assertion `!`, unchecked indexed access without `noUncheckedIndexedAccess`, `JSON.parse` without schema validation |
| Python | `Any`, `typing.cast(...)`, `# type: ignore`, dynamic attribute access via `getattr` with a string, bare `except:` |
| Java | raw types, unchecked casts `(T) obj`, `Optional.get()` without presence check, `@SuppressWarnings("unchecked")` |
| Kotlin | `!!`, unsafe `as` (instead of `as?`), `lateinit` without guaranteed initialization, `@Suppress("UNCHECKED_CAST")` |
| .NET (C#) | null-forgiving `!`, `dynamic`, explicit casts `(T)obj` without type check, `unsafe` blocks |
| Go | ignored errors (`_ = f()`, `v, _ := f()`), type assertion `v.(T)` without `ok`, `any` / `interface{}` in public APIs, `unsafe.Pointer` |
| Rust | `.unwrap()` / `.expect()` on potentially absent/fallible values, `unsafe` blocks, numeric truncation via `as` casts, `mem::transmute` |
| PHP | `mixed`, loose comparison `==`, missing `declare(strict_types=1)` where standard in the project, `@` operator |
| Ruby | `send` / `public_send` with external input, `instance_variable_set`, Sorbet `T.unsafe` / `T.must` without justification |

## 5. Documentation Comments

| Ecosystem | Format | What to Check When an Entity Changes |
|---|---|---|
| JavaScript / TypeScript | JSDoc / TSDoc (`/** ... */`) | `@param`, `@returns`, `@throws`, `@deprecated`; comment attached directly above the exported entity |
| Python | docstrings (PEP 257; Google / NumPy / reST styles) | `Args`, `Returns`, `Raises`; docstring placed inside the function/class rather than as a comment above it |
| Java / Kotlin | Javadoc / KDoc | `@param`, `@return`, `@throws` / `@exception` |
| .NET (C#) | XML-doc (`///`) | `<summary>`, `<param>`, `<returns>`, `<exception>` |
| Go | GoDoc (comment directly above declaration, starting with the entity name) | alignment between entity name and actual behavior |
| Rust | rustdoc (`///`, `//!`) | `# Errors`, `# Panics`, `# Safety` sections; validity of doc-tests |
| PHP | PHPDoc (`/** ... */`) | `@param`, `@return`, `@throws` and their alignment with native type declarations |
| Ruby | YARD / RDoc | `@param`, `@return`, `@raise` |

## 6. Guaranteed Resource Release

| Ecosystem | Idiom | Common Pitfalls |
|---|---|---|
| JavaScript / TypeScript | `try/finally`, `using` / `await using` (Explicit Resource Management), `AbortController` | unreleased pool clients, `setTimeout`/`setInterval` without `clearTimeout`/`clearInterval`, subscriptions without unsubscribe, event listeners without removal |
| Python | `with` / `async with`, `contextlib`, `try/finally` | opening files/connections without a context manager, unclosed HTTP client sessions |
| Java / Kotlin | try-with-resources, `finally`; Kotlin `use { }` | `Connection` / `Stream` / `ResultSet` opened outside try-with-resources |
| .NET (C#) | `using` / `await using`, `IDisposable` / `IAsyncDisposable` | undisposed `DbConnection`, `Stream`, `CancellationTokenSource`; instantiating `HttpClient` per request |
| Go | `defer x.Close()`, `defer cancel()` for `context.WithTimeout` / `WithCancel` | unclosed `rows` / `resp.Body`, goroutine leaks due to missing context cancellation |
| Rust | RAII / `Drop` | holding a `MutexGuard` or transaction across `.await`, leaking via `mem::forget` |
| PHP | `try/finally` | unclosed file descriptors and cursors in long-running workers |
| Ruby | `ensure`, block forms (`File.open { }`, `transaction { }`) | resources opened without a block and without `ensure` |

## 7. Public Exports and Dependency Registration (Blast Radius)

| Ecosystem | Where to Check Seams |
|---|---|
| JavaScript / TypeScript | barrel files (`index.ts`), `exports` field in `package.json`, provider registration in framework DI modules (for example, module `providers` / `exports` / `imports`), path aliases in `tsconfig` |
| Python | `__init__.py`, `__all__`, entry points in `pyproject.toml`, framework app/dependency registration (for example, `INSTALLED_APPS`, `Depends(...)`) |
| Java / Kotlin | container stereotypes and configurations (`@Component`, `@Service`, `@Bean`, `@Configuration`), `module-info.java`, `META-INF/services` |
| .NET (C#) | `IServiceCollection` registrations (`AddScoped` / `AddSingleton` / `AddTransient`), `public` / `internal` modifiers, `InternalsVisibleTo` |
| Go | exported identifiers (capitalized), `internal/` packages, DI library providers when used |
| Rust | `pub` / `pub(crate)`, re-exports in `lib.rs` / `mod.rs`, Cargo features |
| PHP | framework service providers and container configuration, PSR-4 autoload in `composer.json` |
| Ruby | autoloading conventions (file name ↔ constant), initializers, `require` |

## 8. Contract Schemas and Validation

| Ecosystem | Typical Tools |
|---|---|
| JavaScript / TypeScript | `zod`, `class-validator`, `joi`, `yup`, `valibot`, JSON Schema (`ajv`) |
| Python | Pydantic, framework serializers and forms, `marshmallow`, `attrs` / `dataclasses` with validators |
| Java / Kotlin | Jakarta Bean Validation (`@Valid`, `@NotNull`, `@Size`) |
| .NET (C#) | DataAnnotations, FluentValidation |
| Go | `go-playground/validator`, struct tags, manual checks in constructors |
| Rust | `serde` (`deny_unknown_fields`), `validator`, `garde` |
| PHP | framework form/request validators, Symfony Validator |
| Ruby | model validations, Strong Parameters, `dry-validation` |
| Cross-language contracts | OpenAPI / Swagger, GraphQL SDL, Protobuf / gRPC, JSON Schema, AsyncAPI, Avro |

## 9. Weak and Non-Discriminative Assertions

| Ecosystem | Examples That Should Be Replaced with Exact Value/Contract Checks |
|---|---|
| JavaScript / TypeScript | `toBeDefined()`, `toBeTruthy()`, `expect.anything()`, `toHaveBeenCalled()` without checking arguments, snapshots instead of explicit assertions on key fields |
| Python | `assert result`, `assert x is not None`, `mock.assert_called()` without arguments |
| Java / Kotlin | `assertNotNull(...)`, `assertTrue(x != null)`, `verify(mock).call(any())` |
| .NET (C#) | `Assert.NotNull(...)`, `Assert.True(true)`, verifying calls with `Arg.Any<T>()` / `It.IsAny<T>()` where specific arguments matter |
| Go | `assert.NotNil(t, res)`, checking only `err == nil` without verifying the result |
| Rust | `assert!(res.is_ok())`, `assert!(!v.is_empty())` |
| PHP | `assertNotNull(...)`, `assertTrue($x)` instead of `assertSame` |
| Ruby | `be_truthy`, `not_to be_nil`, `be_present` |

## 10. Time Determinism in Tests

| Ecosystem | Tools |
|---|---|
| JavaScript / TypeScript | test runner fake timers (`jest.useFakeTimers()`, `vi.useFakeTimers()`), `@sinonjs/fake-timers`, clock injection |
| Python | `freezegun`, `time-machine`, clock injection |
| Java / Kotlin | `java.time.Clock` injection (`Clock.fixed(...)`), `kotlinx-coroutines-test` for coroutines |
| .NET (C#) | `TimeProvider` and `FakeTimeProvider` |
| Go | clock interface injection instead of direct `time.Now()` |
| Rust | `tokio::time::pause()` for async code, clock injection |
| PHP | `Carbon::setTestNow()`, Symfony Clock `MockClock` |
| Ruby | `travel_to` (ActiveSupport), `Timecop` |

## 11. Numbers: Money, Precision, and Overflow

| Ecosystem | Exact Decimal Types | Integer Limits and Pitfalls |
|---|---|---|
| JavaScript / TypeScript | no built-in decimal: integer minor units, `BigInt`, libraries (`decimal.js`, `big.js`) | `Number.MAX_SAFE_INTEGER` = 2^53−1: 64-bit identifiers (`BIGINT`) from DB/JSON lose precision — pass as string or `BigInt` |
| Python | `decimal.Decimal` | arbitrary-precision integers, but overflow can occur at DB/external format boundaries |
| Java / Kotlin | `BigDecimal` (compare via `compareTo`, not `equals`) | `int` is 32-bit and overflows silently; use `Math.addExact` and equivalents for checked arithmetic |
| .NET (C#) | `decimal` | overflow is `unchecked` by default; use `checked` to enforce overflow checks |
| Go | integer minor units, third-party decimal libraries | `int` size is platform-dependent; overflows silently |
| Rust | `rust_decimal` and equivalents | overflow panics in debug builds and wraps silently in release builds; use `checked_*` / `saturating_*` for explicit control |
| PHP | `bcmath`, money libraries | `int` overflow promotes the value to `float` |
| Ruby | `BigDecimal` | arbitrary-precision integers; pitfalls occur at DB boundaries |

## 12. Data Stores: Locks, Bulk Fetches, Timestamp Precision

### Deadlock Errors (for Verifying Retries and Lock Ordering)
| DBMS | Code |
|---|---|
| PostgreSQL | SQLSTATE `40P01` (`deadlock_detected`); `40001` — serialization failure |
| MySQL / MariaDB (InnoDB) | error `1213` (`ER_LOCK_DEADLOCK`, SQLSTATE `40001`) |
| Microsoft SQL Server | error `1205` |
| Oracle | `ORA-00060` |

### Bulk Fetches Instead of `N+1`
- `WHERE id IN (...)` respecting driver/DBMS parameter count limits (chunk into batches or pass an array for large lists).
- Passing an array as a single parameter where supported by the DBMS (for example, PostgreSQL `WHERE id = ANY($1)`).
- ORM eager-loading mechanisms (eager loading / `include` / `select_related` / `prefetch_related` / `JOIN FETCH` / `Include` and equivalents).

### Keyset Pagination
- Sort by a stable column set with a unique tie-breaker column (`ORDER BY created_at, id`) and build the cursor over the exact same tuple (`(created_at, id) > (:c, :id)`).
- Never build a cursor on a column that is updated during the traversal itself.

### Timestamp Precision (Source of Loss When Building Cursors and Comparing)
| Side | Precision |
|---|---|
| PostgreSQL `timestamp` / `timestamptz` | microseconds |
| MySQL `DATETIME(fsp)` / `TIMESTAMP(fsp)` | up to microseconds; default `fsp = 0` (seconds) |
| SQL Server `datetime2` / `datetime` | 100 ns / ~3.33 ms |
| JavaScript `Date` | milliseconds |
| Python `datetime` | microseconds |
| Java `Instant` / .NET `DateTime` / Go `time.Time` | nanoseconds / 100 ns (ticks) / nanoseconds |
