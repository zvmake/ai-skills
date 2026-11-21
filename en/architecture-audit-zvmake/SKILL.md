---
name: architecture-audit-zvmake
description: Use when conducting a full or targeted architectural audit of a project, checking deviations from requirements, contracts and APIs, layer cleanliness, non-functional risks (performance, scalability, security, error handling, memory leaks), technical debt, and test coverage completeness/quality ("run an architectural audit", "audit the project", "project state audit", "pre-release audit", "check architecture and test coverage", "architecture audit", "project health audit", "test coverage audit").
metadata:
  author: zvmake - https://victorz.ru/about
---

# Architectural Audit of Project State and Test Coverage

This methodology conducts an evidence-based architectural audit of a project on any technology stack and in any AI harness, producing a **two-layer deliverable**:
1. **Human-Readable Chat Report (Decision Brief)** — clear to a stakeholder/executive without code or technical jargon (a 12-item `yes / no` summary table + a prioritized findings list `Finding — Impact and Risks — What to Do` + a coverage and constraint review summary).
2. **Technical Evidence Registry (Evidence Registry)** — with exact `file:line` references, a domain coverage matrix, measurement results, and an item-by-item review of exclusions, required for downstream task specification without re-traversing the codebase.

**Violating the letter of these rules is violating their spirit.**

---

## 1. Strict Audit Boundaries (Read Before Starting)

1. **Strict `Read-Only` Mode for Code and Configurations:**
   - During the audit, modifying source code, tests, database schemas, migrations, configurations, or live environment state is **strictly prohibited**.
   - Parallel domain subagents operate purely statically (file search and reading only, without running builds, test runners, or migrations, so they never compete for ports, databases, or memory).
   - Safe non-mutating (`read-only`) measurements are executed in a coordinated way without parallel races (writing temporary coverage files to the OS temporary directory so `git status` stays clean):
     - the full-denominator test runner coverage pass, fast static checks, and dependency vulnerability audits are executed and analyzed by the **dedicated Step 4 subagent**;
     - targeted diagnostic probes with zero data writes (`EXPLAIN`, read response latency, source size in `readonly` mode) when verifying an `S1/S2` hypothesis in Step 5 may be executed by the lead auditor directly.
   - If the test runner or environment is unavailable in the current workspace, the audit is not blocked and numbers are never fabricated: configurations are inspected statically, and the report's verification summary transparently records what was measured live versus verified from code and configs.
2. **Lead Auditor Context Protection Without Losing the Big Picture:**
   - At the start, the lead auditor personally reads **compact system-wide overview documents** (project rules, high-level architecture and layer boundaries, product goals/roadmap, compact summary data schema, and the top-level list of cross-cutting rules/constraints) to grasp system intent and slice domains cleanly.
   - On projects larger than ~15 files, reading any **large volumes of granular detail** — module source code, test suites, detailed feature spec folders, file-by-file module descriptions, migration histories, large API schemas, package configs, and multi-thousand-line coverage reports — **is delegated to subagents**.
   - Subagents return dense tabular/bulleted summaries without code dumps or raw logs (target length: 1–3 pages, **never truncating real confirmed findings or constraint review rows**), while the lead auditor spot-checks targeted `file:line` slices and reconciles cross-domain seams.
3. **No Mixing of Auditing with Task Specification (Scope Boundary):**
   - This skill is responsible **exclusively for conducting the audit and delivering the report**.
   - Even if the user asks in a single prompt to "run an audit and immediately create tasks / specs", deliver the audit report first and align with the stakeholder on the findings list and product decision forks. Decomposition, ticket creation, and writing detailed technical specs **are never performed** inside the audit itself (use a dedicated task design workflow after audit sign-off).
4. **Storing the Technical Evidence Registry Strictly by Project Rules:**
   - Where to save the Technical Evidence Registry (a project documentation directory in the repository or an external knowledge base) is governed by **project rules** (`AGENTS.md`, `CLAUDE.md`, and equivalents).
   - **If project rules do not specify a storage location for non-code artifacts and the stakeholder did not provide a path in the prompt:** inventing directories by guesswork or dumping the raw technical registry with `file:line` coordinates into the human-readable report is strictly prohibited.
   - In that case, output the human-readable report in chat and at the end (or via the harness's built-in interactive question tool) ask the stakeholder where to save the technical audit report, explicitly explaining that it contains exact `file:line` locations and the coverage matrix essential for downstream task specification.
5. **Evidence Requirement and Filtering Out "Accepted Constraints":**
   - No finding may enter the report without a code-verified `file:line` location and a concrete failure scenario. Unverified subagent hypotheses are either sent back for confirmation or dismissed during spot verification.
   - Constraints already explicitly documented in project rules with an active (not yet triggered) review trigger **are not reported as new defects** — they undergo trigger review and are listed in the constraint review summary. What constitutes a defect is a fired trigger, missing trigger/proof, or a mismatch between the recorded entry and actual code.

---

## 2. Five Blocks and 12 Mandatory Audit Axes

Every project domain is audited strictly across 12 axes (detailed heuristics in `references/audit-checklist.md`, coverage rules in `references/coverage-and-test-quality.md`, stack tools in `references/stack-matrix.md`):

1. **Scope and Deviations:**
   - *1.1. Incomplete work:* unimplemented or partially implemented requirements and acceptance criteria, dead stubs, fields/indexes/endpoints/exports with zero consumers, and drift between operational runbooks (backup, restore, migrations) and actual scripts.
   - *1.2. Unnecessary code (`overengineering`):* duplicate abstractions, parsers, and traversals of the same structures, pass-through wrappers with a single consumer and no layer boundary, unused components, and obsolete build targets.
   - *1.3. Drift from requirements:* divergence of code and test behavior from documented business requirements; debug/showcase routes and extra fields leaking into production without justification in requirements.
2. **Contracts and API:**
   - *2.1. Contracts and API:* end-to-end consistency across `DB schema ↔ domain model ↔ input validation ↔ public API schema (OpenAPI/GraphQL/Protobuf) ↔ client`; single source of truth (SSOT) for enums, limits, and error codes; backward compatibility; startup validation of environment configuration (`fail-fast`).
3. **Architectural Cleanliness:**
   - *3.1. Architectural cleanliness:* adherence to cross-layer dependency direction (`domain ← application ← infrastructure/transport`, UI primitives free of business logic), absence of circular imports, no mixing of transport/DB concerns into domain rules, no non-deterministic calls (current time, global state) inside pure computations, and no proven "God" modules combining unrelated reasons to change (file length alone without violated responsibility boundaries is not a defect).
4. **Non-Functional Requirements:**
   - *4.1. Performance:* absence of `N+1` queries, unindexed full table scans on hot paths, heavy synchronous computations in handlers/comparators, and wasted recomputation of unused aggregates; alignment of actual response latency with target budgets.
   - *4.2. Scalability:* upper query limits and pagination wherever data grows over time; batch processing in background jobs; absence of inter-worker races (atomic job claiming); comparison of current data volume against architectural thresholds.
   - *4.3. Security:* default-deny route protection (`Zero Trust`), resource ownership and tenant isolation checks (`IDOR`), least-privilege database credentials (no bypassing isolation policies or excess write/delete grants), absence of injections, no leaking of secrets/environment/PII into responses or logs, path traversal protection, and up-to-date dependencies.
   - *4.4. Error handling and edge cases:* no swallowed exceptions or false-success statuses on failure, keeping network calls outside DB transactions, explicit timeouts on external calls, idempotency and race protection (`TOCTOU`), lifecycle consistency across related entities (e.g., canceling pending notifications when an entity is deleted/canceled), clean UI rollback on error, and graceful shutdown on termination signals.
   - *4.5. Memory leaks:* absence of unbounded in-process collections/caches/buffers, guaranteed cleanup of event listeners, timers, streams, and chart/DOM instances, and no algorithmic memory growth across periodic background cycles.
5. **Technical Debt and Testing:**
   - *5.1. Workarounds, hardcoding, and anti-patterns:* compiler and linter suppressions, type-system bypasses, scattered magic constants, reading configuration directly while bypassing the validator, and scripts or modules excluded from static analysis.
   - *5.2. Uncovered code and test quality:* audited via the 5-layer model (`references/coverage-and-test-quality.md`):
     - denominator honesty, coverage provider compatibility, and maximum coverage (`100%` of reachable production code via `ratchet` mechanics);
     - completeness of the unreachable-branch registry, exhaustive reconciliation of all inline `ignore` directives in code, and review of past constraints for expired conditions;
     - test quality itself: filtering out empty test cases, bare mock-call assertions, and regex checks against source files while preserving legitimate contract locks and E2E gates.

---

## 3. Step-by-Step Audit Workflow

```
Architectural Audit Progress:
- [ ] Step 1: Read the compact system overview core and inventory paths of detailed artifacts
- [ ] Step 2: Build a project-proportional subagent stream matrix "Stream / Domain × 12 Axes"
- [ ] Step 3: Run parallel static inspection of domains (code + tests + external seams) and requirements
- [ ] Step 4: Run cross-cutting audit of coverage, skipped tests, ignore pragmas, and live checks (1 subagent)
- [ ] Step 5: Reconcile cross-domain seams, spot-verify findings at file:line, and consolidate constraint reviews
- [ ] Step 6: Output the human-readable report in chat and save/confirm the Technical Evidence Registry
```

### Step 1. System Overview Core and Path Inventory (Without Loading Bulk Detail)
Separate sources by level of aggregation (without scanning dependency or build output directories):
- **Read personally into the main context (compact whole-system summary):** root project rules (`AGENTS.md`, `CLAUDE.md`, and equivalents — including where non-code artifacts are stored), high-level architecture map and layer boundaries, product roadmap/goals, compact summary data schema, top-level cross-cutting rules and accepted constraints, and root build/CI manifests (`references/stack-matrix.md`).
- **Do not load in full into the main window; collect as path lists for subagents (bulk detail):** batches of feature product specs and technical designs, file-by-file module docs, DB migration history, large generated API schemas (e.g., multi-thousand-line `openapi.*`), source code, and test suites. If the directory tree of a large repo is itself massive, delegate fast directory inventory to a `read-only` `explore` subagent.
If the project lacks formal documentation, record that for the report's verification summary and rely on repository structure, manifests, and the user's request.

### Step 2. Building the Subagent Stream Matrix (`Stream / Domain × 12 Axes`)
**Before reading modules and tests**, build a matrix of non-overlapping inspection streams proportional to repository scale:
1. **Functional-architectural domains (`Domain 1..N`):** partition the codebase into domains (e.g., API domain services, infrastructure and workers, client and UI kit, shared contracts, scripts/delivery). Every domain must include **the domain's production code, all tests for that domain, and that module's documentation** (audited across all 12 axes, including test quality under Layer 4 of `references/coverage-and-test-quality.md`).
2. **`Requirements, Documentation, and Project Constraint Review` stream:** reads detailed specifications, checks forward and backward traceability (`requirement ↔ code ↔ test`), alignment of versions/env templates/runbooks with actual scripts (`1.1–1.3`, `2.1`), and verifies **whether review triggers have fired for previously accepted architectural, package (`overrides`/advisories), and volume constraints**. (On smaller projects up to ~30–40 files, this stream can be combined with one of the analytical subagents.)
3. **Single `Test Coverage, Denominator, Live Measurement, and ignore Pragmas` stream (at most 1 measurement-running subagent per project):** owns cross-package coverage infrastructure, discovery of disabled/focused tests (`skip`/`only`/`fixme`), exhaustive `ignore`-pragma search, review of coverage exclusions (Layers 1–3 and 5 of `references/coverage-and-test-quality.md`), and single-pass safe `read-only` measurements.
No production or test directory and none of the 12 axes may be left without an owner.

### Step 3. Parallel Static Inspection of Domains and Requirements via Subagents
- **On medium and large codebases (> ~15 files across multiple modules):**
  - Dispatch dedicated `read-only` subagents across the stream matrix (`Domain 1..N` + requirements and project constraints stream) in waves of 4–6, awaiting completion via your harness's native mechanism without active `sleep` polling.
  - **Subagent selection:** use a specialized `architect` subagent (or a cost-efficient model on `explore`/`general` subagents if requested by the user or project rules). If unavailable in the harness, use **built-in harness equivalents** (`general-purpose`, `Explore`/`search`, `Plan`, `task`/`worker`).
  - **Mandatory brief for every Step 3 subagent:**
    - strict static `READ-ONLY` operation with zero file edits and zero build/test execution;
    - for a domain subagent — paths to its domain's code, tests, and module docs, plus the path to `references/audit-checklist.md` and Layer 4 of `references/coverage-and-test-quality.md` (if the harness sandbox blocks subagents from reading files outside the repo root, inline the key checklist items directly into the subagent prompt);
    - mandatory recording of **domain external seams** (which API/event/table contracts the domain exposes to or consumes from neighboring domains, what happens to related jobs/notifications when an entity is deleted/canceled, and which local helpers potentially duplicate shared utilities);
    - for the requirements stream subagent — paths to detailed specs, operational runbooks, and the project constraint registry to verify `requirement ↔ code ↔ test` traceability and check whether constraint triggers have fired (data volumes, upstream patches released for `overrides`/whitelists, stale numbers and versions in docs);
    - return a dense tabular/bulleted report with zero code dumps or filler (all confirmed findings with `file:line` and failure scenario, verified clean zones, and the external seams block).

### Step 4. Cross-Cutting Audit of Coverage, Disabled Tests, `ignore` Pragmas, and Live Measurements (1 Subagent)
To keep package configs and multi-thousand-line coverage output out of the lead auditor's context — and prevent runner contention — spawn **exactly one** dedicated subagent (`qa`, `architect`, or `general`, or the harness equivalent) guided by `references/coverage-and-test-quality.md` (Layers 1–3, 5) and `references/stack-matrix.md`:
1. **Audit of "dormant barriers", tamper-proof gates, and denominators across all packages:** inspect the primary quality gate script and CI (whether a coverage gate with thresholds actually runs and whether bypass loopholes or redundant double runs exist), whether `branches` are enabled, whether the coverage provider is explicit, whether **all** production files (including untested files and validated DTOs/schemas) are included in the denominator, and whether spec files and test harnesses themselves are excluded.
2. **Single live `read-only` measurement and static checks:** if the test runner and static analyzers are available in the environment, run unit tests with coverage across the **full production denominator**, fast `read-only` static checks, and dependency vulnerability audits (`references/stack-matrix.md`), directing temporary coverage artifacts to the OS temp directory (`git status` stays clean), and parse the detailed report **inside the subagent's context**.
   - *If the current harness blocks child subagents from running shell commands:* the subagent performs all static checks in items 1 and 3, while the lead auditor executes the measurement command once, writing the report/JSON summary to the OS temp directory and reading **only the aggregated per-module summary** into main context (never dumping raw per-file coverage tables).
3. **Exhaustive search for disabled tests and `ignore` pragmas (`ignore` & `skip` census):** scan the entire codebase for skipped/focused tests (`skip`, `only`, `fixme`, `xfail` lacking an active justification) and all coverage suppression pragmas for the stack, reconciling every pragma `1-to-1` against the coverage constraint registry and actual code (unregistered pragmas, entries missing proof/trigger, expired trigger conditions).
4. **Subagent response format to the lead auditor:** per-package coverage summary table (plus top uncovered files with line/branch deficits), config/gate defects, discovered `skip`/`only` markers, and a complete item-by-item review table of all `ignore` pragmas and coverage exclusions with `file:line`.

> **Last-resort fallback for Steps 3–4** *(if the harness does not support subagents, or the current agent was spawned as a child subagent under a `depth = 1` cap, or the project is small ≤ ~15 files)*: walk the `Stream × 12 Axes` matrix sequentially using targeted search and narrow line-slice reads, and read only the aggregated summary from the live measurement in the temp directory without loading full files or raw logs.

### Step 5. Cross-Domain Synthesis, Spot Verification of Findings, and Classification (Lead Auditor)
1. **Cross-domain seam reconciliation:** cross-check the "external seams" blocks across subagent reports — look for server-vs-client contract mismatches, missing cleanup/cancellation in background workers when an entity is deleted, drift between production configs (`docker`/CI) and the environment variable schema/`.env.example`, and identical utilities/constants copy-pasted across domains.
2. **Targeted code spot-checks and diagnostic probes:** without re-reading entire modules or test files, read targeted line slices (`file:line`) for every critical and significant finding (running a targeted `read-only` probe of response latency or data volume if needed to confirm an NFR breach). Send unverified hypotheses back to the subagent for clarification or dismiss them with a recorded reason (Section 7 of the Technical Evidence Registry).
3. **Deduplication and resolution triage:** merge findings of the same root cause across streams under a unified remediation action; consolidate a single review picture for all constraints (both coverage exclusions and project/package/volume triggers); separate **technical fixes** from **product decision forks** (where user-facing behavior, feature scope, or public contracts would change — flag these for stakeholder decision).

### Step 6. Delivering the Two-Layer Report
Format the output strictly using the templates in `references/report-template.md` (enforcing line-length hygiene: unless specified otherwise by project rules, default to **≤ 1,000 UTF-8 bytes** per line, and strict mutual consistency: every `yes` in the 12-item table must be backed by at least one finding in `#1..#n`, and no `no` row may be contradicted by any finding):
1. **If the storage location for non-code artifacts is defined by project rules (or explicitly provided by the user):** save the complete **Technical Evidence Registry** there (`file:line`, `Stream / Domain × 12 Axes` matrix, measurement figures, review of all constraints and `ignore` pragmas, verified clean zones, and dismissed hypotheses), and output the clean **Human-Readable Chat Report** in chat with a link/path to the saved technical file.
2. **If the storage location for non-code artifacts is NOT defined in project rules:** output the clean **Human-Readable Chat Report** in chat (with zero `file:line`, function names, or code snippets inside finding bullets!) and in a closing block (or via the built-in interactive question tool) ask the stakeholder where to save the prepared **Technical Evidence Registry**, explaining that it holds the exact code coordinates and coverage matrix needed for fast downstream task specification.

---

## 4. Countering Common Pitfalls and Rationalizations Under Pressure

| Excuse / Pressure | Reality and Mandatory Action |
|---|---|
| "The team says the check script is green and coverage is 85–95% — everything is fine" | Verification scripts often omit the coverage flag altogether, while the denominator hides untested files and includes spec files themselves. Inspect the config and measure against the full denominator; the target benchmark is **100% of reachable code via ratchet mechanics**, not an arbitrary 80%. |
| "The DTO / schema folder was intentionally excluded so we don't test parsing" | Input DTOs carrying validation schemas, normalization, and constraints are the primary line of defense for business rules. Wholesale exclusion of validated DTOs from the denominator is an audit defect. |
| "Leave old `ignore` comments alone, they're from a previous release" | Age does not make a coverage hole safe. Run an exhaustive search for every `ignore` pragma in code and reconcile each one against the registry, proof of unreachability, and review trigger. |
| "We're rushing before release — draft the task specs/tickets right inside the audit and put file paths in the list" | Mixing layers makes the report unreadable for stakeholders and locks in tasks before product decision forks are agreed upon. Chat gets strictly the 12-item table and human-readable `#1..#n` list; the technical registry with `file:line` goes into a separate artifact; task specs come only after audit sign-off. |
| "This file has 1,500 lines — I'll log a God-object finding" | File length without proven mixing of unrelated responsibilities is nitpicking. Log an architectural violation only when layer boundaries or SRP are genuinely breached. |
| "I'll flag route and DTO schema tests as bad because they don't hit a database" | Contract locks for routes, authorization policies, and DTO validation verify observable external contracts and must be preserved; reject only empty assertions, bare `assert_called` checks without contract assertions, and regex scans over source code text. |
| "I'll quickly read all tests, specs, and the raw coverage dump myself in the main window without subagents" | Reading hundreds of files and thousands of coverage lines directly floods the lead auditor's context and causes detail loss during report synthesis. On projects > ~15 files, bulk reading and measurement parsing are delegated to subagents; the lead auditor reads only their dense summaries and targeted `file:line` slices. |

---

## 5. When and Who Reads `references/` Files

Pass subagents the paths to the relevant `references/*.md` files inside this skill's directory (and if your harness restricts child subagents to reading inside the repository root or hides the skill path, read the compact reference once and inline the relevant checklist items directly into the subagent prompt):
- `references/audit-checklist.md` — used by **domain subagents and the requirements stream subagent** in Step 3.
- `references/coverage-and-test-quality.md` — **Layer 4** is used by domain subagents (Step 3) to audit the completeness and quality of their domain's tests, while **the entire document** is used by the **dedicated cross-cutting coverage subagent** in Step 4.
- `references/stack-matrix.md` — used in Step 2 to identify the stack and by the **dedicated coverage subagent** in Step 4 (full-denominator and branch flags, coverage provider pitfalls, search patterns for `ignore` pragmas / disabled tests, and `read-only` static check commands).
- `references/report-template.md` — **must be read by the lead auditor before Step 6**: exact templates for the human-readable chat report and the Technical Evidence Registry.
