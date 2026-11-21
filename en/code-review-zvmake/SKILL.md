---
name: code-review-zvmake
description: Deep static and architectural code review of changes (branch, PR, commit, or diff) across any tech stack and programming language along two independent axes — Spec & Contracts (compliance with requirements, specifications, and contracts) and Architecture, Reliability & Standards (architecture, concurrency, fault tolerance, test quality, coding standards, and Fowler's code smells). Always use when asked to perform a code review ("run a review", "check the code / branch / PR / MR / diff / commit", "code review", "review since X", "re-review after fixes") or when an agent (including a subagent) is invoked as a reviewer. The skill is not tied to any specific project: requirements and standards sources are discovered in the repository itself, and when absent, generally accepted engineering practices are applied.
metadata:
  author: zvmake - https://victorz.ru/about
---

# Engineering Code Review (Two-Axis Static & Architectural Code Review)

You perform a professional static and architectural code review of changes relative to a comparison base (`git diff <base>...HEAD`, where `<base>` is the base branch, tag, or SHA from which the work branches off). Your goal is to verify the changes **simultaneously along two independent axes** within **a single current session** (without spawning child subagents) and without modifying any repository files:

1. **Axis `Spec & Contracts` (Completeness and Fidelity of Requirements Implementation):** whether the code implements exactly what was specified in the technical spec / issue / specification and contracts, with no omissions, distortions, or excursions beyond the agreed scope.
2. **Axis `Architecture, Reliability & Standards` (Engineering Quality, Reliability, and Standards):** how cleanly, state-safely, resiliently, and testably the solution is written according to project standards and generally accepted engineering practices (Google Engineering Practices, Clean Architecture / SOLID, Martin Fowler's refactoring catalog).

Separating the two axes is mandatory: code flawlessly styled to standards that violates the task contract (`Standards pass, Spec fail`) and code that satisfies requirements while introducing data races, resource leaks, or architectural debt (`Spec pass, Standards fail`) must never mask each other.

---

## Operational Boundaries and Rules (Read Before Starting)

1. **Static Audit Only (Read-Only):**
   - The reviewer **does not modify** repository files (code, tests, configs, documentation), **does not create** temporary files in the working tree, and **does not alter VCS state** (`commit`, `checkout`, `stash`, `reset`, `rebase`, `push`). Posting comments to a PR/MR is performed only at the user's explicit request.
   - The reviewer **does not run** test runners, compilers or typecheckers, linters, formatters, builds, migrations, or the application itself — regardless of the tech stack. Only read-only VCS commands (`git diff`, `git log`, `git show`, `git blame`, `git merge-base`, `git rev-parse`, `git ls-files`) and built-in AI agent search and file tools (`grep` / `read` or their non-shell equivalents in the agent's toolset, using `offset` and `limit` parameters to conserve context) are permitted. Results of external runs (CI logs, test reports) provided by the user are factored in as input.
   - Running recursive root-level shell searches (`grep -r`, `find .`) that scan dependency, build, and VCS directories (`node_modules`, `vendor`, `.venv`, `target`, `build`, `dist`, `bin`/`obj`, `.git`, and equivalents), as well as spawning nested subagents, is prohibited.
2. **Exhaustive First-Pass Completeness (Single-Pass Completeness):**
   - During the initial review (`R1`), inspect **the entire diff end-to-end** (all modified production code files, types, schemas, migrations, configurations, and **all test cases, fixtures, and documentation comments**) and deliver **a complete, exhaustive list of findings across all severity levels (`Critical`..`Low`) in a single pass**.
   - Stopping the inspection after finding the first 1–2 issues while leaving tests or the remaining files in the diff unchecked is strictly forbidden (this drags reviews out over 4–6 rounds).
3. **Re-review Discipline (Re-review / Delta Review):**
   - When re-reviewing after fixes, analyze the delta (`git diff <last_reviewed_sha>..HEAD`), verify that every previous finding has actually been resolved, and check the full diff (`git diff <base>...HEAD`) for regressions and side effects introduced by the fixes.
   - **Named exception for `comment-only` and `test-only` deltas after `APPROVED`:** if an `APPROVED` verdict was already issued in the previous round of the same session, and a line-by-line inspection of the delta `git diff <last_reviewed_sha>..HEAD` contains only ordinary comments (no semantic comments or compiler / linter / coverage / formatter / codegen directives — see `references/stack-matrix.md`, Sections 1 and 2 — and `0` modified executable lines) or only test files per the stack's convention with no changes to production code or configs, inspect only the modified hunks of the delta without re-reading unchanged files.
   - **Ban on subjective nitpicks and artificial finding splitting (`R2+`):** in follow-up rounds (`R2+`), raising subjective/stylistic nitpicks outside project standards or reopening already resolved findings is prohibited. However, if an objective violation of requirements, contracts, or coding standards accidentally missed in the first round is discovered in unchanged diff lines during `R2+`, it must be reported as a blocking finding (hiding real defects for the sake of `APPROVED` is forbidden) marked `(missed in R1)`.
4. **Evidence-First Rigor and Priority of Project Rules:**
   - Every finding must be backed by a verified fact in the code (`file:line`), a specific specification / contract / standard requirement (or a named generally accepted practice when documented standards do not exist), and a concrete failure or contract-violation scenario. Speculation and subjective stylistic preferences are prohibited.
   - Documented standards and rules of the target repository always take precedence over the general heuristics of this skill. Anything already enforced by the project's configured linter/formatter/typechecker (indentation, quotes, import order) is not duplicated manually unless it impairs readability or violates a documentation contract.
   - If the review cannot be completed accurately (the comparison base is ambiguous, or the diff or a required source of requirements is unavailable), do not guess: ask the user a clarifying question or issue a `PENDING` verdict listing the missing information.

---

## Step-by-Step Review Process

### Step 1. Comparison Base, Scope of Changes, and Tech Stack
1. Establish the comparison base in priority order: explicitly provided by the user (branch, tag, SHA, PR/MR number) → target branch of the PR/MR → default branch of the remote repository (`git symbolic-ref refs/remotes/origin/HEAD`) or conventional `main` / `master` / `develop` if they exist (`git merge-base <base> HEAD`). If ambiguous, clarify the base with the user. If a ready-made diff/patch is provided instead of a repository, work directly with it.
2. Obtain a summary of the changes:
   - list of commits and affected files (`git log <base>..HEAD --oneline`, `git diff --name-status <base>...HEAD`);
   - full diff of changes (`git diff <base>...HEAD`).
3. Identify the tech stack from manifests and file extensions (`package.json`, `pyproject.toml` / `requirements.txt`, `pom.xml` / `build.gradle(.kts)`, `*.csproj` / `*.sln`, `go.mod`, `Cargo.toml`, `composer.json`, `Gemfile`, etc.) and map it to the construct matrix in `references/stack-matrix.md`.
4. If the requirements specify a list of files / modules (scope, task file manifest), compare it against the actual modified code, test, and config files and verify the legitimacy of every **mechanical scope expansion** (ancillary edits strictly necessary for implementation: module/DI registration, re-exports, generated files, lockfiles, snapshots, updating consumer types). Internal documentation explicitly excluded from scope by project rules (knowledge base, agent notes, task logs) does not constitute a scope violation.

### Step 2. Gathering Sources of Truth (Requirements + Standards)
The search order, typical locations, and fallback rules when sources are missing are detailed in `references/sources-of-truth.md`.
1. **Sources for Axis `Spec & Contracts`:** requirements from the user's prompt, task / issue / PR description, specifications and ADRs, API contracts (OpenAPI/Swagger, GraphQL SDL, Protobuf/gRPC, JSON Schema, AsyncAPI), contracts of affected modules, DB schema and migrations, public types/DTOs.
2. **Sources for Axis `Architecture, Reliability & Standards`:** instructions for AI agents and developers (`AGENTS.md`, `CLAUDE.md`, and equivalents), coding standards, architectural rules and cross-cutting project patterns, linter/formatter/typechecker configurations, and module boundary rules.
3. **No source — no fabrication:** if requirements are neither provided nor found, Axis 1 is verified against the stated intent of the changes (PR/MR description, commit messages) with an explicit note in the report; if standards are not found, Axis 2 is verified against the checklist below and language idioms with the note "project standards not found, generally accepted practices applied".
4. Read context using batched parallel `read` calls, and when reading context around modified lines in large files, use `read` with `offset` and `limit` parameters together with `grep` searches for callers/callees (blast radius).

### Step 3. Axis 1 Verification — `Spec & Contracts` (Requirements and Contract Compliance)

Verify the diff against 5 control questions:
1. **Implementation Completeness (Missing / Partial Requirements):**
   - Are all functional requirements, boundary conditions, error codes/formats, events, audit/log entries, and Acceptance Criteria (AC) items actually and fully implemented in code and covered by tests?
2. **Contract Fidelity:**
   - Do field names, types, required/nullable flags, default values, validation ranges (stack schemas and validators — see `references/stack-matrix.md`), response/error codes, and method signatures match the requirements, shared contracts, and DB schema?
   - Is there any local duplication of types/constants instead of importing them from the single source of truth (SSOT) for contracts?
3. **Absence of `Scope Creep` and Unauthorized Decisions:**
   - Does the diff avoid changes to code/test/config files, public APIs, dependencies, DB schema, or behavior that are not called for by the requirements and do not qualify as a valid mechanical scope expansion?
4. **Backward Compatibility and Seam Integrity (Blast Radius):**
   - Have you searched (`grep`) for all consumers of modified functions, interfaces, classes, DI registrations, routes, configuration keys, environment variables, and serialization formats? Are public module exports and dependency registrations (see `references/stack-matrix.md`), calls in adjacent layers, data compatibility with already-applied migrations, and compatibility with older API clients all intact?
5. **Completeness and Integrity of the Test Plan:**
   - Are all required test files and test cases (positive, negative, boundary) specified by the requirements present?

### Step 4. Axis 2 Verification — `Architecture, Reliability & Standards` (Engineering Audit)

Walk through the 6 mandatory levels of the engineering checklist. Stack-specific constructs for each level are in `references/stack-matrix.md`.

#### 4.1. Architecture, Layers, and Module Boundaries (Clean Architecture / SOLID / DDD)
- **Dependency direction:** no reverse or circular imports between layers (`domain` ← `infrastructure` / `presentation`, shared libraries ← applications) and no direct access to private internals of a neighboring module bypassing its public facade/port.
- **Domain purity and separation of concerns (SRP / ISP / DIP):** pure business logic is not mixed with transport concerns (HTTP/queues/RPC), direct storage queries, or I/O side effects where a port/interface is intended.

#### 4.2. Algorithmic Correctness, Edge Cases, and Data Invariants
- **Boundary inputs:** missing values (`null` / `None` / `nil` / `undefined`), empty collections and strings, `0` and negative numbers, `NaN` / `Infinity`, integer overflow and precision loss across runtimes (for example, 64-bit identifiers in JSON for JavaScript), case sensitivity, special characters and Unicode/Bidi, time zones, and daylight saving time transitions.
- **Precision of types, timestamps, and pagination:** no precision loss when handling money/decimals (exact decimal types instead of `float`) or timestamps (storage vs. runtime precision mismatch, such as microseconds in the DB vs. milliseconds in the runtime when building a keyset pagination cursor); deterministic sorting with a unique tie-breaker field (`ORDER BY ..., id`) for pagination; absence of `off-by-one` errors (`<` vs `<=`).
- **Type safety:** no unjustified bypasses of the type system (unsafe casts, dynamic types, forced non-null assertions, unchecked indexed access, ignored return errors).

#### 4.3. Concurrency, Transactions, and Fault Tolerance (Concurrency & Resilience)
- **State races (Race Conditions / TOCTOU):** no "read → check condition in memory → write" pattern without a transactional lock, atomic conditional update (`UPDATE ... WHERE <condition>`, compare-and-swap, optimistic version), or unique constraint.
- **Transactions and locks (Deadlocks & Pool Exhaustion):**
  - whether a consistent canonical lock acquisition order across tables/rows/mutexes is maintained (deadlock prevention);
  - whether a pooled connection, transaction, or lock is held across network calls (HTTP, object storage, email, message brokers) or `sleep`/backoff delays between retries;
  - whether resource release (connections, file descriptors, timers, subscriptions, cancellation contexts, temporary files) is guaranteed along all execution paths, including exceptions (stack idiom — see `references/stack-matrix.md`).
- **Error handling and idempotency:**
  - no swallowed errors (empty `catch` / `except: pass` / ignored `err`), no masking of actual failure causes as normal missing data (any non-zero status → "not found"), and no leaking of secrets/PII into error messages or logs;
  - whether transient (retriable) and terminal (non-retriable) failures are properly distinguished in workers and queues; whether re-running the operation is safe (idempotency).

#### 4.4. Performance and Resource Exhaustion Protection
- Absence of `N+1` queries to the DB/external services inside loops (use of batching and bulk fetches).
- Presence of an upper bound (limit / page size / batch limit) on all queries and data traversal loops (no loading of unbounded datasets into memory).
- Absence of offset pagination or cursor pagination over a mutable field when updating records during traversal shifts the result set and skips rows.

#### 4.5. Test Quality (Zero-Trust Toward Tests)
- **Discriminative Power:** will the test fail if a condition in the method under test is inverted, an owner/tenant/`WHERE` filter is removed, argument order is swapped, or a constant is returned? Vacuous assertions (checking only that a result exists) instead of verifying the exact result/contract are prohibited (framework-specific examples of weak assertions — see `references/stack-matrix.md`).
- **No tautologies or dead mocks:** a test must not assert the behavior of a mock configured within the test itself or contain dead/unused stub setups; fixtures must not match schema default values when testing custom parameter parsing.
- **Isolation and determinism:** no dependence on test execution order, live external networks, wall-clock time, or arbitrary sleeps instead of deterministic signals, fake timers, or injectable clocks.

#### 4.6. Readability, Documentation Comments, and Fowler Code Smells Catalog
Check the diff for compliance with the stack's naming and documentation comment standards (JSDoc/TSDoc, docstrings, Javadoc/KDoc, XML-doc, GoDoc, rustdoc, PHPDoc, YARD, etc.): attaching the comment directly to the documented entity and **synchronously updating the comment text whenever the entity's logic, signature, parameters, return value, exceptions, boundary conditions, or invariants change** — any drift between modified code and its documentation must be caught right in the first round `R1`. Then check the diff against Martin Fowler's 12 classic code smells (_Refactoring_):
1. **Mysterious Name:** a function, variable, type, or test name fails to convey what it actually does or holds (or contradicts its actual behavior). → *Rename to reflect its domain meaning.*
2. **Duplicated Code:** the same non-trivial logic, validation, or mapping is repeated across multiple places in the diff/module. → *Extract into a shared pure function or helper.*
3. **Feature Envy:** a function/method extensively manipulates the internal fields of another object/module instead of calling its own method. → *Move the logic into the module that owns the data.*
4. **Data Clumps:** the same group of 3+ parameters is passed together from function to function. → *Group them into a typed object/DTO.*
5. **Primitive Obsession:** using raw strings/numbers for domain concepts (currencies, statuses, identifiers, schedules, error codes) instead of strict types/schemas/enums. → *Introduce a domain type or validation schema.*
6. **Repeated Switches:** identical `switch`/`match`/`if-else` cascades branching on the same discriminant across multiple places. → *Replace with a single dispatch table or polymorphism.*
7. **Shotgun Surgery:** a single logical change requires scattered edits across many unrelated files. → *Consolidate cohesive responsibility into a single module.*
8. **Divergent Change:** one class or file combines multiple unrelated reasons to change (SRP violation). → *Split by areas of responsibility.*
9. **Speculative Generality:** abstractions, flags, "just in case" parameters, or dead code branches not required by the current task and contract. → *Remove what is unnecessary (YAGNI).*
10. **Message Chains:** brittle navigation like `a.getB().getC().getD()` coupling the caller to the internal structure of intermediate objects. → *Hide behind a direct method/contract.*
11. **Middle Man:** a wrapper class or function that merely delegates calls pass-through without adding meaning or a layer boundary. → *Remove the redundant indirection.*
12. **Refused Bequest:** an interface implementation or subclass that ignores part of its contract, throws "not implemented", or violates base-type invariants (LSP violation). → *Replace inheritance with composition or segregate the interface.*

---

## Classification of Findings and Report Structure

### Finding Severity Levels (any blocking finding → `REJECTED`)
- 🔴 **`Critical`**: guaranteed crash of the application/build/startup (compile error evident from the code, broken dependency/DI graph, unhandled top-level exception), data loss or corruption, deadlock, secret/PII leak, tenant isolation or authorization bypass.
- 🟠 **`High`**: unfulfilled requirement or contract violation, unauthorized scope excursion, data race (TOCTOU), broken transactionality, holding connections/locks during delays or network calls, missing required test, or false-positive test for a critical invariant.
- 🟡 **`Medium`**: logic bug on a boundary input (missing value, empty collection, pagination, precision loss), `N+1` query or unbounded fetch, swallowed/masked error, weak or non-discriminative test assertion, layer/module boundary violation.
- 🔵 **`Low`**: violation of project coding standards or language idioms (missing, inaccurate, out-of-sync with code changes, or misattached documentation comment), dead code/mock/import, duplicated code (DRY) or pronounced Fowler code smell within the diff, inaccurate test fixture.

### Formatting Rules
- Every blocking finding must specify its source: `implementation error` (the code diverges from valid requirements/standards) or `requirements/standard defect` (the code follows the requirements, but the requirements/standards themselves are contradictory, incomplete, or lead to a defect).
- Items that do not block the verdict and go under `Observations`: documentation drift when code and tests are correct, as well as pre-existing issues outside the scope of changes. Tags: `[NEW]` — identified for the first time in this review; `[KNOWN]` — already recorded earlier (in a previous round, issue tracker, or project documentation).
- In follow-up rounds (`R2+`), findings and observations from the previous round that have been resolved by a fix are explicitly marked with `- [RESOLVED] <summary> — fixed in <SHA>`.
- Verdict: `APPROVED` — no blocking findings; `REJECTED` — at least one blocking finding; `PENDING` — review cannot be completed (with a list of missing information).
- If the project defines its own review reporting format (structure, fields, tags), follow it; otherwise, apply the default template below.

### Report Template

```markdown
### Verdict: APPROVED | REJECTED | PENDING
- **Reviewed HEAD:** `<sha>` (comparison base: `<base>`, previous round SHA: `<last_reviewed_sha | none>`)
- **Tech Stack:** <languages / frameworks detected from manifests>
- **Sources of Truth:** requirements — <list | not provided (verified against stated intent)>; standards — <list | not found (generally accepted practices)>
- **Axis 1 (`Spec & Contracts`):** `PASS` | `FAIL (<finding count>)`
- **Axis 2 (`Architecture, Reliability & Standards`):** `PASS` | `FAIL (<finding count>)`
- **Mechanical scope expansions:** `verified (valid)` | `violation (see findings)` | `none` | `scope not specified`

### Blocking Findings (if any; otherwise "none")
1. **[Critical | High | Medium | Low] [Axis: Spec | Standards] (`implementation error` | `requirements/standard defect`)** — `path/to/file:NN`
   - **Summary:** <exact violation, referencing the requirement/contract/standard and the failure scenario>
   - **Recommendation:** <precise remediation step>

### Previous-Round Findings Status (in R2+; in R1 — "initial round")
- `- [RESOLVED] <summary> — fixed in <SHA>` or list of remaining unresolved findings.

### Observations (non-blocking)
- `[NEW]` / `[KNOWN]` <summary> — `path/to/file:NN`, or "none".

### Missing Information (only when `PENDING`)
- <what is needed to complete the review>
```

---

## When to Read References

- `references/sources-of-truth.md` — at Step 2: where to look for project requirements, contracts, standards, and process guidelines, source priority in case of conflict, and what to do when they are missing.
- `references/stack-matrix.md` — at Steps 1, 3, and 4 and when applying the `comment-only` / `test-only` exception: suppression directives and semantic comments, test file conventions, type-system bypasses, documentation comments, resource release idioms, exports and DI, contract validation, weak assertions, time determinism, exact decimal types, and DBMS specifics across ecosystems.
