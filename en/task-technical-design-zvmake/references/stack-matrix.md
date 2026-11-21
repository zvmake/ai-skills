# Stack-Specific Construct Matrix for Technical Spec Design and Audits

Reference guide for adapting the universal steps in `SKILL.md` to a project's concrete technology stack. Identify the stack in Steps 1–2 from repository manifests (`package.json`, `pyproject.toml` / `requirements.txt`, `pom.xml` / `build.gradle(.kts)`, `*.csproj` / `*.sln`, `go.mod`, `Cargo.toml`, `composer.json`, `Gemfile`) and build/CI configurations.

The tables below are ecosystem landmarks: always verify against the exact libraries and versions pinned in the target repository's manifests.

---

## 1. Contracts, Types, and Validation Schemas (Section 5 of the Technical Spec)

Include only type, schema, and signature declarations in the technical spec **without implementing business method bodies**:

| Ecosystem | Contract and Validation Representation |
|---|---|
| **JavaScript / TypeScript** | TypeScript `interface` / `type`, function/method signatures, `zod` / `valibot` / `yup` schemas / DTOs with `class-validator`, JSON Schema / OpenAPI |
| **Python** | type-hinted signatures (PEP 484/604), `Pydantic` `BaseModel` / `TypeAdapter`, `TypedDict`, `dataclass(frozen=True)`, `Protocol`, DRF / `marshmallow` serializers |
| **Java / Kotlin** | `interface`, Java `record` / Kotlin `data class` and `sealed interface`, Jakarta Bean Validation annotations (`@NotNull`, `@Size`, `@Valid`) |
| **.NET (C#)** | `interface`, `record` / `readonly record struct`, signatures with nullable reference types, `FluentValidation` / `DataAnnotations` |
| **Go** | exported `struct` types with serialization/validation tags (`json`, `validate`), minimal consumer-side `interface` definitions, `func(..., ctx context.Context) (..., error)` signatures |
| **Rust** | `struct` / `enum` with `#[derive(Serialize, Deserialize)]` (`serde`), `trait`, `Result<T, DomainError>` types, `validator` / `garde` |
| **PHP** | `interface`, `readonly class` / strictly typed DTOs (`declare(strict_types=1)`), `enum`, Symfony Validator attributes / Form Request |
| **Ruby** | RBS / Sorbet `sig` signatures, `Data.define` / `Struct`, `dry-schema` / `dry-validation`, Strong Parameters |

---

## 2. Public Export Points, Module Registration, and Seams (Section 4 "File Manifest")

When assembling the file manifest and running surface reconnaissance, always check whether modifying a contract or adding a service requires updates at wiring points:

| Ecosystem | Seam Files Frequently Forgotten in the Manifest |
|---|---|
| **JavaScript / TypeScript** | barrel index files (`index.ts`), `exports` in `package.json`, DI modules (`*.module.ts`: `providers`, `exports`, `imports`), routers, `tsconfig*.json` path aliases |
| **Python** | `__init__.py` (`__all__`), router wiring (`include_router`, `urlpatterns`), dependency factories (`Depends`), worker task registration (`celery_app`, `autodiscover_tasks`), `alembic/env.py` (importing new models) |
| **Java / Kotlin** | `@Configuration` / `@Bean`, `module-info.java` module descriptors, `META-INF/services`, controller/filter/converter registration |
| **.NET (C#)** | DI registration extensions (`IServiceCollection`: `AddScoped` / `AddSingleton`), endpoint mapping in `Program.cs`, `DbContext` (`DbSet<T>`, `OnModelCreating`) |
| **Go** | `New*` constructors and dependency graph wiring in `cmd/.../main.go` or Wire/Fx providers, route registration on the mux/router |
| **Rust** | module declarations and re-exports (`mod`, `pub use`) in `lib.rs` / `mod.rs` / `main.rs`, route/state wiring (`Router::new().route(...).with_state(...)`), `Cargo.toml` features |
| **PHP** | ServiceProvider / `services.yaml`, route files (`routes/api.php`, `routes.yaml`), `composer.json` autoload |
| **Ruby** | `config/routes.rb`, initializers, Zeitwerk autoloading (file-path-to-module-name alignment) |

---

## 3. Transactions, Concurrency, and Locks (Section 6 "Algorithm")

In the technical spec algorithm, explicitly specify the race-condition defense mechanism (`TOCTOU`, `lost update`, `double spend / double refund`) and keep network I/O outside DB transactions:

- **Atomic DB mutation:** conditional `UPDATE ... SET counter = counter - :delta WHERE id = :id AND status = 'ACTIVE' AND counter >= :delta` checking affected row count (`rowcount == 1`), or pessimistic row locking `SELECT ... FOR UPDATE` (`with_for_update()` in SQLAlchemy/Django, `@Lock(PESSIMISTIC_WRITE)` in JPA, `FOR UPDATE` in SQL/QueryBuilder) in a strictly fixed table order (e.g., always `Document → TenantQuota` to prevent deadlocks).
- **Isolating transactions from external network I/O:** calls to object storage (S3), external HTTP/gRPC APIs, mail gateways, and message brokers must never execute inside an open DB transaction holding locks. Use the Transactional Outbox pattern or two-phase statuses (`PENDING_UPLOAD → ACTIVE`, `ACTIVE → PENDING_PURGE`) paired with an idempotent background sweeper and explicit failure compensation.
- **Exact types for money, quotas, and time:** integer minor units (`int64` / `BigInt` — kopecks, cents, bytes) or exact decimal types (`Decimal`, `BigDecimal`, `NUMERIC(p, s)`) instead of `float`/`double`; timestamps strictly in UTC accounting for the DBMS storage precision.

---

## 4. Test Plan and the Boundary Against Text Content Locks (Section 11 of the Technical Spec)

1. **Forbidden (text content locks against executable code and comments):**
   - Never design tests that read production code or script source files (`.ts`, `.js`, `.py`, `.java`, `.kt`, `.cs`, `.go`, `.rs`, `.php`, `.rb`, `.sh`) as plain text (`readFileSync`, `Path.read_text`, `os.ReadFile`, etc.) to assert substrings, regular expressions, or words inside doc comments (`JSDoc`, `docstrings`, `Javadoc`, `XML-doc`, `rustdoc`).
   - Verify every behavioral, validation, transactional, or DI rule **by invoking the real code/endpoint/handler** with controlled inputs and asserting the return value, DB/mock state, and side effects.
2. **Permitted exception for static checks on declarative artifacts:**
   - Static structural inspection is permitted solely for **non-executable configuration, infrastructure, and schema files** (dependency manifests `package.json` / `pyproject.toml` / `Cargo.toml`, build and linter configs, schema files `*.prisma` / `openapi.yaml` / `*.proto`, SQL migration files `*.sql`, `.gitattributes`) that are not callable functions.

---

## 5. Standard Executable Commands for Acceptance Criteria (Section 13 of the Technical Spec)

Prefer **the target repository's standard scripts** (from `package.json` `scripts`, `Makefile`, or CI pipeline). When no wrappers exist, fall back to standard ecosystem commands:

| Ecosystem | Typecheck / Compile | Linter / Formatter | Targeted Test Run |
|---|---|---|---|
| **JS / TS** | `npm run typecheck` / `npx tsc --noEmit` | `npm run lint` | `npx vitest run <path>` / `npx jest <path>` |
| **Python** | `mypy <path>` / `pyright <path>` | `ruff check <path>` | `pytest <path> -q` |
| **Java / Kotlin** | `./gradlew testClasses` / `mvn test-compile` | `./gradlew checkstyleMain detekt` | `./gradlew test --tests "<Pattern>"` |
| **.NET (C#)** | `dotnet build --no-restore` | `dotnet format --verify-no-changes` | `dotnet test --filter "<FullyQualifiedName>"` |
| **Go** | `go build ./...` | `golangci-lint run` / `go vet ./...` | `go test -race ./path/...` |
| **Rust** | `cargo check --all-targets` | `cargo clippy --all-targets -- -D warnings` | `cargo test <test_name>` |
| **PHP** | `vendor/bin/phpstan analyse` | `vendor/bin/phpcs` / `pint --test` | `vendor/bin/phpunit <path>` |
| **Ruby** | `bundle exec srb tc` / `steep check` | `bundle exec rubocop <path>` | `bundle exec rspec <path>` |
