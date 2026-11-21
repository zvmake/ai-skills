# Practical 12-Axis Architectural Audit Checklist

Use this checklist in domain subagents and the requirements stream subagent (Step 3), as well as during targeted spot-verification of significant findings by the lead auditor (Step 5). Verify **actual code, tests, and configurations**, not declarations in documentation.

---

## Block 1. Scope and Deviations

### 1.1. Incomplete Work
- **Forward requirement traceability (`Requirement / AC → Code → Test`):** is every functional and non-functional requirement from the specification/roadmap actually implemented, wired into entry points (routes, workers, DI, UI), and locked by a test? Are any requirements marked complete while failing or breaching latency budgets on live data?
- **Unwired components ("written, never called"):** services, validators, middleware, background workers, DB indexes, and fields that have `0` actual call sites in the production flow.
- **Operational readiness and runbooks:** do backup, restore, DB migration, and deployment scripts match the operations runbook (e.g., does the restore guide assume a full cluster/role dump when the backup script dumps only a single user schema; do migrations and drift-guards run automatically rather than manually from memory)?
- **Environment and locale configurations:** do secondary build profiles (localizations, previews, workers) inherit production budgets, minification, and environment replacements?

### 1.2. Unnecessary Code (`Overengineering`)
- **Duplicate mechanisms and traversals:** are there 2–3 independent implementations of environment config parsing, entity tree traversal, cursor pagination, or error formatting across different modules?
- **Abstractions and components without consumers (`YAGNI`):** generic interfaces with a single implementation and no layer boundary, UI components and props used solely on a demo showcase page, or duplicate API endpoints returning data already exposed by another contract.
- **Dead build legacy:** obsolete build targets, dead npm/CLI scripts, and duplicate runs of the same linter inside the top-level quality gate script.

### 1.3. Drift from Requirements (`Scope Drift & Creep`)
- **Distorted business rules in code and tests:** cases where a developer implemented a simplified branch and locked it in with a unit test contrary to the specification (chart boundary buckets, rounding rules, status transitions).
- **Leakage of dev/internal features into production:** debug routes, internal design-system showcases, or diagnostic pages bundled into production builds without an environment gate; persisting fields in the DB explicitly prohibited by privacy or scope requirements.
- **Documentation drift and review of project constraints:** internal contradictions across project docs, product version mismatches between manifests and lockfiles, documented modules/aliases/thresholds that do not exist, and **fired triggers on previously accepted project constraints** (an upstream patch released for a temporary package `override`/whitelist, DB/bundle volume crossing an architectural threshold, or an older constraint wording becoming overly broad or outdated).

---

## Block 2. Contracts and API

### 2.1. Contracts and API
- **End-to-end chain integrity (`DB ↔ Domain ↔ Input Validation ↔ Public API Schema ↔ Client`):** do field names, types, required flags, `nullable` markers, and valid ranges match across every layer?
- **Single Source of Truth (`SSOT`) for enums and constants:** are `enum` values, page size limits, and error codes in validators, OpenAPI/GraphQL/Protobuf schemas, and client code derived from a single constant/type, or copy-pasted as string literals (causing serialization to break when a new status like `REFUNDED` is added)?
- **Status state machines:** does every status-transition method validate whether transitioning from the current state is legal (preventing cancellation of an already shipped/refunded order or overwriting history on a completed task)?
- **Error uniformity and idempotency:** is a uniform error envelope and closed error-code vocabulary enforced across all routes (including `404`/`429`/DB errors); is idempotency supported for retried mutating requests (`PUT`, payments, creation with an idempotency key)?
- **Startup environment validation (`Fail-Fast Env`):** are all environment variables (including storage hosts and ports) strictly validated on application startup, and is `.env.example` synchronized with actual production variables?

---

## Block 3. Architectural Cleanliness

### 3.1. Architectural Cleanliness (`SoC`, `SOLID`, Layer Boundaries)
- **Dependency direction and cycles:** does the domain core import transport frameworks (`HTTPException`, controllers, ORM sessions), does the frontend pull in server packages or heavy backend schemas, or does the UI kit contain domain business logic and API calls? Are layer boundaries enforced automatically by linter rules?
- **Purity of reactive and computed values:** are there calls to mutable global state (`Date.now()`, `Math.random()`, reading `window`/`process.env`) inside pure selectors and `computed` values that fail to recompute when time advances?
- **Separation of Concerns (`SRP`) without line-count formalism:** flag "God" classes/services only when a single module genuinely combines unrelated reasons to change (e.g., orchestrating 7 sync phases, raw SQL queries, and HTTP transport headers). A large yet cohesive domain module that respects layer boundaries is not a defect.

---

## Block 4. Non-Functional Requirements (NFRs)

### 4.1. Performance
- **Queries inside loops (`N+1`) and redundant reads:** fetching related records or checking permissions one by one inside a loop/transaction instead of batched `WHERE id IN (...)` / `JOIN`; reading a heavy settings snapshot on every lightweight request.
- **Heavy scans and indexes:** do composite DB indexes match actual query predicates (`tenant_id + filter + sort column`); are there repeated full history scans or expensive locale formatters (`Intl`, regex compilation) instantiated inside a sort comparator on every comparison?
- **Static asset caching and builds:** are unhashed files (`favicon`, `sprite.svg`, `index.html`) served with permanent cache headers (`expires 1y` / `immutable`), or are expensive aggregates recomputed even when hidden by the active filter?

### 4.2. Scalability
- **Mandatory upper query limits:** does **every** list query in APIs and background jobs enforce a hard upper bound (`LIMIT` / `take` / page size) rather than loading all account records into memory and filtering in application code?
- **Background workers and concurrent execution:** is it safe to run 2 application/worker instances simultaneously (atomic job claiming via `FOR UPDATE SKIP LOCKED` / `UPDATE ... RETURNING`, idempotent schedulers, configurable DB connection pool size instead of a hardcoded constant)?
- **Batch mutations and volume triggers:** does an "apply to all" action fire `N` sequential HTTP requests and full recalculations; has actual DB/message volume approached the architecture's upper design budgets?

### 4.3. Security
- **`Zero Trust` model and `IDOR` (`CWE-639`, `CWE-862`):** are all routes protected by authentication/authorization by default (except an explicit allowlist of public endpoints); does **every** read/update/delete query scope by owner or `tenant_id`?
- **DB privileges and isolation (`RLS` / `GRANT`):** if the project relies on Row-Level Security, does the application verify at startup that its DB role lacks superuser/`BYPASSRLS` privileges (which silently bypass isolation policies)? Does the application role hold excessive `UPDATE`/`DELETE` grants on immutable audit logs or legal records?
- **Secrets, logs, and external inputs (`CWE-200`, `CWE-78`, `CWE-22`, `CWE-89`, `CWE-79`...):** no leaking of environment variables, tokens, OS paths, or PII in responses or logs; parameterized queries; spawning child processes without `shell`; path normalization for filesystem and object-storage keys; no bypassing `CSP`/HTML sanitization; clean dependency vulnerability audit.

### 4.4. Error Handling and Edge Cases
- **No silent swallowing or false success:** empty `catch` / `except: pass` blocks, recording "sync succeeded" after swallowing a network failure, or suppressing reference-data load failures on the frontend so a server outage masquerades as an "empty list".
- **Transactions and external network calls:** is an open DB transaction (and pooled connection) held across external HTTP/S3/SMTP calls or retry backoff sleeps; are explicit timeouts configured on every network client; are `close()` calls guarded inside `finally` blocks?
- **State races (`TOCTOU` and UI response races) and screen state completeness:** are balance/quota/promo-code deductions atomic (`UPDATE ... WHERE count < max` or transactional locking); is the client protected from stale out-of-order responses overwriting newer selections or terminal states (generation counter / `AbortController` / `switchMap`) and from stuck `busy`/`loading` flags; are distinct `loading / empty / error` states and baseline accessibility (`a11y`: non-empty accessible control names and declared audit budgets) maintained?
- **Coupled lifecycles and operational failures:** are pending background jobs/notifications canceled when their parent entity is soft-deleted or canceled; is free disk space checked **before** writing a heavy backup dump rather than after; are `SIGINT`/`SIGTERM` signals handled in scripts that temporarily mutate environment configuration?

### 4.5. Memory Leaks
- **Long-lived server-side in-memory structures:** global arrays, `Map`/`Set` instances, caches, trace buffers, and rate-limit dictionaries lacking size bounds (`LRU` / `maxlen`) and TTL eviction.
- **Client subscriptions and browser resources:** unsubscribing streams and event listeners on component teardown, clearing `setInterval`/`setTimeout`, calling `dispose()`/`disconnect()` on charts (`ECharts`/Canvas), `ResizeObserver`/`IntersectionObserver`, and `matchMedia`, and revoking `URL.createObjectURL`.
- **Algorithmic memory growth in sync loops:** does a periodic worker re-read the entire DB history or giant JSON blobs into the heap every minute due to a resetting cursor?

---

## Block 5. Technical Debt and Testing

### 5.1. Workarounds, Hardcoding, and Anti-Patterns
- Temporary workaround markers (`TODO`, `FIXME`, `HACK`, `XXX`), type-checker and linter suppressions (`any`, `@ts-ignore`, `# type: ignore`, `eslint-disable`, `nolint`) lacking architectural justification.
- Magic numbers and strings duplicated across layers; reading environment variables directly inside business logic bypassing the centralized config schema; utility/project scripts excluded from linting and type checking.

### 5.2. Uncovered Code and Test Quality
- Executed **across all 5 layers** defined in `references/coverage-and-test-quality.md`, split across subagents:
  - *within each domain (domain subagent, Step 3):* auditing domain test completeness and quality under **Layer 4** (uncovered business rules, missing integration/E2E scenarios, filtering out empty "tests for the sake of coverage", bare mock-call checks, and regex scans over source code text while preserving legitimate contract locks) + recording local `ignore` pragmas in the domain;
  - *across the entire project (dedicated coverage subagent, Step 4):* auditing **Layers 1–3 and 5** (explicit full denominator and `ratchet` toward `100%` of reachable code, compatible coverage provider, checking for "dormant gates" in CI, scanning for disabled tests `skip`/`only`/`fixme`, exhaustive reconciliation of all `ignore` pragmas against the registry, proofs, and review triggers, plus a single live `read-only` coverage run).

---

## Mandatory Addendum to Every Domain Subagent Report: External Seams

So cross-module defects never slip between isolated subagents, every domain subagent concisely lists at the end of its report:
- which contracts/events/tables the domain consumes from neighboring domains or exposes outward (including `API ↔ Client` pairs and `Entity deletion/cancellation ↔ Background workers/notifications`);
- which local helpers/constants (pagination, error formatting, environment parsing) are implemented inside the domain and may duplicate neighboring modules.
