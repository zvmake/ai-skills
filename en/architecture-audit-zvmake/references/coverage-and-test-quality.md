# Audit Rule: Test Coverage and Scenario Gates (5 Layers)

The goal of auditing tests is to achieve **maximum genuine protection of logic against regressions** (target benchmark: `100%` of reachable production code) while eliminating both dangerous extremes:
1. **False-green percentage** (where a high number is achieved by excluding inconvenient files, letting files without specs drop out of the denominator, suppressing branches via `ignore` without proof, or writing empty "tests for the sake of coverage").
2. **Destructive formalism** (where an auditor demands pointless tests for pure types/rule-free field mapping, tries to paper over compiler artifacts via file exclusion lists, or mistakenly rejects valuable DTO validation and route contract locks).

Audit the testing setup strictly across the 5 layers below, dividing bulk reading among subagents to protect the lead auditor's context:
- **Dedicated cross-cutting coverage subagent (Step 4, strictly 1 instance per project):** audits **Layers 1, 2, 3, and 5** (package configs and denominators, `ratchet`, coverage providers, exhaustive `ignore`-pragma search, constraint registry and trigger reconciliation, CI barriers) and parses the single live measurement summary.
- **Domain `read-only` subagents (Step 3, in parallel without running test runners):** audit **Layer 4** within their domain boundaries (completeness and quality of domain tests, presence of integration/E2E locks, filtering out empty cases and regex scans over source code while preserving legitimate contract locks) and note local `ignore` pragmas in their domain.
- **Lead auditor (Step 5):** receives dense subagent summaries (with zero truncation of findings or review entries) and spot-checks targeted `file:line` slices for significant findings without reading the entire test suite manually.

---

## Layer 1. Metric Scope (Honest Denominator and `Ratchet` Mechanics)

1. **Exact threshold and `ratchet` mechanics (upward-only ratchet):**
   - Coverage thresholds apply to measured unit/integration coverage of production code and are set as exact numbers no lower than the actually achieved level (`ratchet`: thresholds may only move upward as gaps are closed, up to `100%` of reachable code).
   - Vague targets like "around 80–90%", "roughly 100%", or arbitrary threshold padding below actual coverage are not permitted.
   - **Distinguish `rebaseline` from `lowering`:**
     - *Rebaselining (`rebaseline`)* — a legitimate baseline recalculation when expanding the denominator (including previously invisible production files) or switching coverage tools/providers (percentages across different instrumenters are not directly comparable).
     - *Lowering (`lowering`)* — an actual drop in coverage within the same denominator and provider; permissible **exclusively by explicit stakeholder decision** with a documented reason and recovery trigger.
2. **Explicit and complete denominator (protection against "invisible files"):**
   - Test runner configuration must explicitly include **all production source code** of the module/service in coverage calculation, even if a file is never imported by any existing test. When a runner computes coverage only over files loaded during test execution, an entire untested worker or service has `0` impact on the percentage — a critical configuration defect.
   - Verify that test files, mocks, and fixtures themselves **are excluded from the denominator** (letting `100%`-executed test files into the denominator artificially inflates overall coverage and masks production gaps).
   - Verify that **branch coverage** is enabled wherever the stack's tooling supports it, not merely `lines`/`statements`.
3. **Closed list of infrastructure exclusions from the denominator:**
   - Without a dedicated entry in the constraint registry, unit-coverage denominators may exclude only pure rule-free infrastructure boilerplate: test files and test helpers themselves, pure type declarations with zero runtime code, process bootstrap entrypoints, declarative DI module registration containers, auto-generated client/schema code, declarative SQL migrations, and environment `seed` scripts.
   - Extending exclusions beyond this closed list (e.g., excluding pure re-export `index` barrels or declarative adapters) is permissible **only via a recorded decision with a review trigger**; hidden secondary path-ignore lists are prohibited.
4. **No wholesale exclusion of DTOs and contract schemas:**
   - Input DTOs, request validation schemas, and domain object constructors that enforce range checks, formats, string normalization, conditional requiredness, or type coercion are **executable defensive code** and **must remain in the denominator**.
   - Declarative API documentation wrappers with zero executable branches either remain in the denominator and are covered through schema instantiation/assembly, or are governed by an explicit registry entry with a trigger — never used as an excuse to exclude an entire `dto/` or `schemas/` directory.
5. **Transpilation and macro artifacts are fixed via measurement configuration, not exclusions:**
   - When a compiler, decorator-metadata transpiler, or macro code generator emits synthetic branches absent from the developer's source logic, excluding those files from coverage or plastering them with `ignore` pragmas is prohibited (doing so hides real bugs in the same file).
   - Solve this by selecting a compatible coverage provider for that layer (see `references/stack-matrix.md`) and declaring the provider explicitly in every config; relying on an implicit runner default is not permitted.
6. **E2E is not measured by line coverage:**
   - End-to-end tests serve as a **scenario gate**, not a source of line-coverage percentage. Critical user journeys and cross-service flows are evaluated by scenario presence, green execution, and verification of observable outcomes.

---

## Layer 2. Constraint Registry (Unreachable Branches) and `ignore` Pragmas

1. **The `100% of reachable code` formula:**
   - If an uncovered code path is **reachable** (boundary input, external service failure, invalid argument, race condition) — write a test for it.
   - If an uncovered code path is **dead code** with no business purpose — delete it rather than preserving it with a test or registry entry.
   - Only when a path is an **objectively unreachable defensive branch** (e.g., a compiler `exhaustive check`, an invariant already ruled out by an upstream DB/type barrier, or a foreign-OS branch inside an isolated runner) is it recorded as a documented constraint.
2. **Six mandatory fields for every constraint registry entry:**
   - Entry `ID`;
   - Exact file path and function/code region;
   - Technical mechanism of unreachability;
   - **Proof of unreachability** (verified call sites / type or schema guarantee);
   - **Concrete review trigger** (what code, architecture, or tooling change requires removing the entry);
   - Date recorded.
   - *Audit rule:* any entry missing proof of unreachability or a concrete review trigger (a dash, "not covered yet", "hard to test") is a **defect**.
3. **Evolving legacy group entries without halting development:**
   - Every new constraint must be created in full 6-field form (or backed by an exact uncovered-item budget equal to the registry entry count).
   - Historical class-level entries from earlier project phases (provided they carry a clear trigger) are migrated to item-by-item 6-field form incrementally or when touching the file, without demanding a project freeze just to rewrite archival wording — provided they do not mask real reachable coverage holes.
4. **Strict control over inline coverage suppression pragmas (`ignore` in code):**
   - Source-level coverage suppression directives (`istanbul/v8/c8 ignore`, `# pragma: no cover`, `//coverage:ignore`, `[ExcludeFromCodeCoverage]`, and equivalents) are permissible only by deliberate architectural decision referencing a registry entry/ticket and review trigger, scoped narrowly to the specific branch (disabling coverage across an entire file or hiding business conditions and real error `catch` blocks under `ignore` is prohibited).
   - Also verify that the pragma syntax matches the active coverage provider (a pragma from a different tool either does nothing or creates a false sense of control).

---

## Layer 3. Mandatory Review of Previously Recorded Constraints on Every Audit

On **every** architectural audit, perform an exhaustive reconciliation across `Constraint Registry ↔ Actual Code ↔ All ignore Pragmas in Repository`:
1. Scan the entire source tree for all inline coverage suppression pragmas and match them `1-to-1` against the registry and coverage config exclusions. Any "silent" pragma in code absent from the registry is an audit finding.
2. For every registry entry and every non-trivial config exclusion, inspect actual code to check **whether its review trigger has fired** (e.g., a temporary stub was replaced by a live client, new callers appeared, the runner/framework was upgraded, the file no longer exists, or line shifts moved the pragma onto live logic).
3. Whenever a constraint's condition no longer holds, record a requirement in the report to **remove the constraint and cover the code path with tests**.

---

## Layer 4. Test Quality (Guarding Against "Tests for the Sake of Coverage" Without Banning Valid Tests)

One hundred percent line execution is worthless if assertions fail to catch broken logic. At the same time, an auditor must never dismantle working contract barriers.

### 4.1. What Constitutes a Test Quality Defect (Flagged by the Audit)
1. **Empty and assertion-free cases ("test for the sake of coverage"):**
   - a test invokes a function/method with zero meaningful assertions, or checks only `defined / truthy / did not throw`;
   - a test asserts **exclusively that a mock was called** (`toHaveBeenCalled` / `assert_called_once`) without asserting the return value, persisted state, passed contract payload, or error code/status on invalid input.
2. **Tautologies and self-referential checks:**
   - a test stubs a mock to return constant `X` and asserts that the service returned `X`, bypassing real transformation/filtering logic;
   - a test imports a constant from production code and compares it to itself (or duplicates a literal instead of verifying the public schema against the single source of truth).
3. **Textual content locks over executable source code and comments:**
   - tests that read function/class/script source files from disk as strings and run regexes against comments/docstrings or statement ordering inside a function body are brittle and useless for verifying behavior — require replacing them with behavioral tests and linter rules.
4. **Missing integration / E2E locks on critical domain paths:**
   - when an entire domain is covered solely by unit tests with 100% mocked storage/transport, real SQL query bugs, broken migrations, serialization mismatches, tenant isolation bugs (`RLS` / `tenant_id`), and concurrency races stay invisible. In every domain, check for integration or E2E tests covering critical write paths, calculations, access control, and external integrations.
5. **Disabled and focused tests (`skip` / `only` / `fixme` / `xfail`):**
   - forgotten focus modifiers (`.only`, `fit`, `fdescribe`) silently shrink the entire suite to a single test while still exiting green, whereas unjustified skipped tests (`skip`, `fixme`, `xfail`, `@Disabled`, `#[ignore]`) lacking an active trigger conceal broken requirements.

### 4.2. What Is LEGITIMATE and Valuable (DO NOT Reject!)
1. **Service-boundary contract locks:**
   - input DTO/schema validation tests (boundary values, formats, exact validation error codes);
   - tests verifying route metadata, attached auth/role policies, HTTP/RPC status codes, and alignment between published OpenAPI/GraphQL/Protobuf schemas and domain constants;
   - regression locks on ORM/DB query parameters (provided they complement rather than completely replace integration tests against a real test database on critical paths).
2. **Static locks on non-executable declarative artifacts:**
   - meta-tests reading non-executable configs (`package.json`, coverage configs, migration schemas, lockfile policies) to enforce infrastructure invariants are completely legitimate.
3. **No pointless tests on rule-free pass-through mapping:**
   - trivial glue code containing zero conditions or rules (pure getters/setters, `1:1` field-to-field copying with no transformation) does not need dedicated synthetic unit tests (it is covered naturally by caller scenarios or the closed exclusion list);
   - **however, any code containing even a single rule** (rounding and minor currency units/cents, date and timezone conversion, case/whitespace normalization, fallback precedence `a ?? b`, status branching, error-code mapping) is **not** trivial and must have direct positive and boundary test cases.

---

## Layer 5. Automated Barriers ("A Rule Without a Barrier Is Just a Wish")

Verify whether the coverage setup is protected against silent future degradation:
1. **No "dormant gates" or bypass loopholes:** the test execution step **with coverage threshold enforcement** (along with key integration/audit gates) is genuinely wired into the primary quality gate script and CI pipeline, avoids running identical linters/suites twice in vain, and cannot be forced green in production checks by passing an arbitrary external allowlist outside an explicit test mode.
2. **Configuration integrity across packages:** every module/package in a monorepo or service explicitly declares its coverage provider, non-empty production denominator, branch coverage, and thresholds (no "forgotten" newly added packages missing a coverage block).
3. **Build-system cache invalidation:** where task/test caching is used (`Nx`, `Turborepo`, `Bazel`, `Gradle`, etc.), changes to baseline threshold files and root runner configs are included in cache inputs so stale cache hits cannot mask a coverage regression.
