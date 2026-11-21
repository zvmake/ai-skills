---
name: task-technical-design-zvmake
description: Use when you need to design, decompose, refine, or review technical specifications (technical specs / task specs) for a single task or a batch of tasks before handing them off to development, perform pre-design surface reconnaissance (blast radius), or conduct an evidence-based audit of a specific cross-cutting property/invariant across module boundaries ("design a task / batch of tasks", "write / update technical spec", "draft a task specification", "run surface recon for a task area", "audit a cross-cutting invariant in code", "write technical spec", "design task specification").
metadata:
  author: zvmake - https://victorz.ru/about
---

# Task Technical Spec Design, Surface Reconnaissance, and Cross-Cutting Property Audits

This methodology turns a business requirement, defect, or audit finding into a **self-contained technical specification (technical spec)** (individually or as a batch) or into an **evidence-based audit of a specific cross-cutting property/invariant**. The skill is not tied to any specific project, programming language, or AI agent runtime: sources of requirements, schemas, and standards are discovered inside the repository (`references/sources-of-truth.md`), and stack-specific constructs are determined from project manifests (`references/stack-matrix.md`).

**Violating the letter of these rules is violating their spirit.**

---

## 1. Principle: What Makes a Task Self-Contained

**Task handoff readiness criterion:** a developer can implement the task from start to finish without asking the architect a single question and without making any architectural or product decisions on their own.

### Three Unconditional Prohibitions for Any Issued Technical Spec

| Prohibited in a Technical Spec | Why It Leads to Rework |
|---|---|
| Phrasing like "implement by analogy", "as usual", "in the standard way" | The spec author's and developer's "analogy" differ (and existing modules are often inconsistent); the result is rework during code review |
| Slogan requirements without an algorithm ("ensure idempotency", "protect against race conditions / IDOR", "maintain security") | The developer will invent an ad-hoc mechanism that diverges from the rest of the system or misses an edge-case failure |
| Leftover open questions and conditional forks ("clarify during implementation", "TBD", "at developer's discretion", "pending tech lead confirmation: option A or B") | An open question during implementation means either blocked work or silently guessing business behavior |

**Formal handoff gate (HARD):** a task **is never handed off to development** while the "Open Questions" subsection of the technical spec is non-empty.
- **Immediate resolution of decision forks with the stakeholder (no deferral):**
  - if during design you uncover a **product decision fork** (changing user-facing behavior, an external contract, or work scope) or missing input data — it is **strictly forbidden** to defer questions "for later", park the current task as a draft with open questions, or issue a technical spec with substituted "safe defaults pending confirmation";
  - you must **immediately ask the stakeholder all identified questions in a single batch** (using the harness's built-in interactive question tool if available, or outputting the question batch directly in chat and stopping until answered; when running as a subagent, immediately return the question batch to the calling agent to forward to the stakeholder): for each question, provide the core issue, options with pros/cons, and your own recommendation listed first and marked `(Recommended)`;
  - once you receive the stakeholder's answers, immediately resolve the decision forks and issue the finished technical spec with an empty "Open Questions" subsection.

**Design boundaries:**
- The spec author defines and locks down **the scope of changes, contracts, data schemas, step-by-step algorithms, edge cases, error handling, security controls, and the test plan**.
- Finished executable production implementation code and codebase files **are not written** during technical spec design (use only signatures, types/interfaces/schemas without method bodies, pseudocode, and diagrams).
- UI markup is not written: for UI tasks, the technical spec locks down element composition, behavior, states, and UI components used (from the design system or the project's existing UI kit) — the developer writes markup and styles from mockups/prototypes (or, if none exist, from the state composition defined in the technical spec and the project's existing components).

---

## 2. Task Design Workflow and Organizing Spec Batches

Execute strictly in sequence across all 12 steps. Skipping the first two steps is the primary cause of technical specs that break against real code.

```
Task design progress:
- [ ] Step 1: Gather project requirement sources and standards
- [ ] Step 2: Verify inputs against actual code (>15 files -> recon; cross-cutting risk -> audit)
- [ ] Step 3: Define the goal (single sentence) and an explicit "Out of Scope" block (≥ 2 exclusions)
- [ ] Step 4: Verify / design the data model and migrations
- [ ] Step 5: Lock down exact contracts without method bodies
- [ ] Step 6: Write the step-by-step algorithm, transaction boundaries, and lock ordering
- [ ] Step 7: Build the invariants and edge-cases table with rationale
- [ ] Step 8: Address applicable security threat classes (CWE + concrete control)
- [ ] Step 9: Reference project cross-cutting rules / standards / ADRs without restating them
- [ ] Step 10: Write an executable test plan free of source-code content locks
- [ ] Step 11: Record measurable Acceptance Criteria (command / observable outcome)
- [ ] Step 12: Complete the 15-item self-check checklist, verify "Open Questions" is empty and the "Completion Record" placeholder is present
```

- **Step 1. Gather requirement sources.** Read the input request, relevant specification sections, data schema/migrations, architecture documentation, stack standards, contracts of affected modules, screen mockups/prototypes (for UI), and the log of known project incidents/limitations (discovery order in `references/sources-of-truth.md`). Record exact references for the "Canonical Sources" section.
- **Step 2. Verify against code reality.**
  - Check the codebase using the harness's built-in file search and read tools (reading targeted line ranges or running safe read-only commands like `git grep` / `rg`, excluding dependency and build directories) to confirm that every referenced file, module, table, column, function/method, script, and package actually exists. Documentation and code diverge regularly: relying on a nonexistent method or column is a critical technical spec defect.
  - If the property under review is cross-cutting and the cost of a miss is high, execute Section 5 ("Large-Scale Cross-Cutting Property Audit") first.
  - If the change surface is unknown up front and requires inspecting more than ~15 files or multiple modules, execute the "Pre-Design Surface Reconnaissance" subsection below.
- **Step 3. Define boundaries.** State the goal in a single sentence and explicitly list what is **excluded** from the task ("Out of Scope"). If product decision forks are discovered, **do not defer them** — ask the stakeholder immediately (Section 1), obtain answers, and close them before issuing the technical spec.
- **Step 4. Design the data model (if applicable).** Confirm that every field in contracts/DTOs and UI either already exists in the database schema/models or is added via a migration within this task.
- **Step 5. Lock down contracts.** Write out exact function/method signatures, interfaces, types, validation schemas, DTOs, constant names and exact values, endpoint/event routes and schemas, and error codes — without implementing method bodies (`references/stack-matrix.md`).
- **Step 6. Write the algorithm.** Provide step-by-step pseudocode for every non-trivial operation: validation order, canonical lock acquisition order, transaction boundaries, rollback points, and what executes **outside** the transaction (e.g., external network calls, object storage, message brokers) and why.
- **Step 7. Build the edge-cases table.** Format each row as: `input / situation → expected result → rationale`. The "rationale" column is mandatory — it protects logic against arbitrary "optimization" during coding and code review.
- **Step 8. Walk through threat classes.** For each vulnerability class applicable to the task, specify the `CWE` identifier and a **concrete technical control** (for example: "linear scan with no regex quantifiers, input length ≤ 253 characters — CWE-1333", "query strictly by the `(id, tenant_id)` pair returning a uniform `404` for both foreign and missing resources — CWE-639").
- **Step 9. Reference applicable cross-cutting project rules.** List codes/links to active architectural conventions, ADRs, standards, or project patterns. Do not copy general project rule text into the technical spec — link to it, and explicitly justify any task-specific deviations. (If the project has no formalized shared rules, state all mandatory invariants directly inside the technical spec sections.)
- **Step 10. Create the test plan.** Specify exact test file paths, test case names/scenarios, mocking rules (what is mocked vs. what is forbidden to mock), mandatory negative and security cases, diff coverage thresholds, and classification of objectively unreachable defensive branches (if the newly introduced code contains any).
- **Step 11. Write Acceptance Criteria (AC).** Every criterion must be verifiable via a concrete executable stack command or an unambiguously observable outcome.
- **Step 12. Run Section 4 ("Pre-Handoff Self-Check Checklist")** across all 15 items, verify that the "Open Questions" subsection is empty, and confirm that the "Completion Record" placeholder is included at the end of Section 14.

### Pre-Design Surface Reconnaissance

- **When to apply:** the surface of a requirement or finding is unknown up front, and covering it requires reading more than ~15 files or touches multiple modules/packages.
- **Who executes it:**
  - By default — specialized `read-only` subagents: `explore` (for rapid code inventory), `general` (for cross-checking specifications, documentation, and code), and as an exception when the inventory requires architectural interpretation (contracts, transactions, access isolation, module boundaries), `architect` with an explicit prohibition on edits. The subagent neither edits files nor commits; await its result via your harness's mechanism (synchronous return or background notification without active `sleep` polling).
  - **If the named subagents (`explore`, `general`, `architect`) are absent in the harness:** the primary agent must use **purpose-equivalent subagents available in the current harness** (for example, a built-in search subagent `Explore` / `search`, a general-purpose subagent `general-purpose` / `task` / `worker`, or an analytical subagent `Plan`), passing strict `read-only` instructions in the prompt (forbidding file edits and commits).
  - *Ultimate fallback (if the harness has no subagent mechanism, or the current agent is itself running as a child subagent and the harness caps subagent nesting at `depth = 1`):* do not attempt to spawn nested subagents — perform a dedicated preliminary pass using targeted search queries and record a written surface inventory **before** designing contracts.
- **What reconnaissance returns:** a surface inventory down to `file:line` precision (or the stack's navigation equivalent) — files to modify, contracts and **all their consumers** (blast radius), tests and fixtures, user-facing strings/locators (for UI), configurations, and public entry/export/DI-container registration points (`references/stack-matrix.md`). Template in `references/template-recon.md`.
- **Spec author's duty:** re-verify every reconnaissance finding against the code before including it in the technical spec and file manifest (unverified findings never enter the technical spec). Reconnaissance inventories the surface of a single task and **does not replace** a large-scale cross-cutting property audit (in an audit, the recon inventory serves only as input for building the coverage matrix).

### Spec Batches, Storage, Backward Compatibility, and Spec Immutability

- **Storing and recording tasks and technical specs — strictly per project rules:**
  - tasks and technical specs may be maintained either in the repository filesystem or in external issue-tracking systems (`Jira`, `YouTrack`, `Linear`, `GitHub/GitLab Issues`, etc. via built-in harness MCP/CLI tools);
  - the exact storage location, numbering format, task registration procedure, and status-recording workflow are governed by **the target project's rules** (`AGENTS.md`, `CLAUDE.md`, etc. — see `references/sources-of-truth.md`) or explicit user instructions; if no rules are documented and no location is specified, **do not guess directory paths** — ask the user immediately.
- **Batch of technical specs:** when designing a batch of tasks, the 12-step workflow is mandatory for every technical spec. If the same code file appears in the file manifests of two or more open technical specs, an explicit dependency (execution order) must be set between the tasks or the tasks must be merged — silent manifest overlap is forbidden (it causes merge conflicts). For a batch of 5 or more tasks, apply the "Delegating Batch Spec Design" subsection below.
- **Decomposing retrospective test-coverage backfill tasks (by context budget):**
  - coverage gaps in existing code (identified during an audit or tech-debt review) must neither be piggybacked onto unrelated product tasks **nor lumped into one oversized task spanning multiple domains/packages** (the implementer will exhaust context on fixtures and mocks across unrelated subsystems);
  - slice retrospective coverage backfill into compact tasks bounded to a single module (1–3 cohesive target files per implementer context), having first separated in Step 2 dead code for removal, reachable branches for tests, and objectively unreachable defensive branches for the limitations registry;
  - when spanning multiple packages, extract the final global threshold bump (`ratchet`) and consolidation of the unreachable-branch registry into a dedicated closing task with explicit dependencies on all preceding coverage tasks (accounting for test-runner config overlaps in the manifest matrix).
- **Backward compatibility of previously issued open technical specs:** updating design rules (adding a technical spec section or checklist item) does not invalidate previously designed open technical specs — unaccepted tasks are updated the next time they are touched. Bulk-rewriting already issued open technical specs is performed only with explicit stakeholder approval.
- **Immutability of technical specs for accepted (completed) tasks:**
  - when creating a technical spec, leave an unfilled closing "Completion Record" block at the end of Section 14; once the task is implemented, accepted, and that block is filled in by the implementer (at the end of the technical spec or on the issue-tracker card per project rules), the technical spec becomes the task's historical record and **is never edited retroactively** (neither to add new decisions nor to revoke prior ones);
  - any change to the behavior, contract, or scope of a previously closed task is issued as a **new task** per project rules referencing the source task ID, while active documentation and the task registry carry the current state ("changes move forward; history stays immutable").

### Delegating Batch Spec Design (≥ 5 Tasks)

- **When to apply:** designing a batch of **5 or more technical specs** simultaneously, or when covering the batch requires reading more than ~15 files across multiple modules (1–4 compact tasks or 1–2 large tasks are designed directly by the lead agent).
- **What is delegated and subagent mode:**
  - Drafting detailed technical specs is delegated to specialized `architect` subagents (if `architect` is absent in the harness — to equivalent analytical harness subagents: `general` / `general-purpose` / `Plan`): **1–2 technical specs per subagent, in waves of 4–6** (awaiting completion via the harness model without `sleep` polling).
  - *Ultimate fallback (if subagents are unsupported, or the current agent is itself running as a child subagent under a `depth = 1` cap):* the lead agent designs the technical specs directly in sequential chunks while maintaining the shared manifest overlap matrix.
  - This mode is distinct from `read-only` reconnaissance and auditing: when storing technical specs as files in the repository, the subagent **writes only its assigned technical spec files** (and when managing tasks in an issue tracker, returns the finished Markdown technical spec for the lead agent to publish). The subagent is **strictly forbidden** from editing the task registry/queue, shared architecture documentation, cross-cutting rules, module descriptions, production code, or configurations, and from making commits.
  - Every subagent technical spec must respect the line-length limit (if not specified by the project — default ≤ 1,000 UTF-8 bytes), have an empty "Open Questions" subsection, and contain code-verified manifest paths; the subagent's reply in chat to the lead agent must be **at most 12 lines** (ID, goal, number of manifest files, dependencies, confirmation that "Open Questions" is empty, 2–3 risks).
  - **If a subagent uncovers an unaccounted decision fork or blocker:** when verifying against code reveals a product decision fork or a conflict with the batch's shared contract, the subagent is forbidden from silently inventing a business decision just to keep "Open Questions" empty or leaving `TBD` — it halts issuance of that technical spec and immediately returns the question to the lead agent (the lead agent resolves technical alignment issues and escalates product decision forks to the stakeholder per Section 1).
- **What is NOT delegated (performed exclusively by the lead agent):** task decomposition and boundaries, assigning IDs and placing tasks in the registry/tracker per project rules, the dependency graph and manifest overlap matrix, cross-cutting architectural decisions and shared contracts, updating shared project documentation, and final acceptance of every technical spec.
- **Workflow and acceptance by the lead agent:**
  1. The lead agent records decomposition, IDs, placement, and task dependencies in the registry/tracker per project rules.
  2. Builds a brief for each subagent: ID, title, stage, and working branch; source (audit finding numbers, source task ID, or requirement items); goal and boundaries; dependencies and seams with neighboring tasks in the batch; mandatory shared contracts and cross-cutting project rules; required 14-section structure (`references/template-spec.md`) and the empty "Open Questions" requirement.
  3. Reviews and accepts every subagent technical spec against **Section 4 ("Pre-Handoff Self-Check Checklist", all 15 items)**, personally verifying the file manifest and high-risk contract/error-code points against actual code (mutation conditions, validation order, signatures, status codes) and checking that every item of the source finding is captured in "Goal" without loss.
  4. Consolidates the **file manifest overlap matrix** across the entire batch: a single path appearing in two or more technical specs requires an explicit dependency with execution ordering or merging the tasks (silent overlap is forbidden).
  5. Returns defects to the same subagent as a targeted list (`item → what to fix → where`) rather than manually rewriting the whole technical spec (except minor edits); closing open questions with "at the developer's discretion" is forbidden.
  6. Records acceptance in the "Resolved Questions" subsection of Section 14 with the line `Technical spec accepted: verified <key nodes>; residual risks: <list | none>` (leaving the "Completion Record" placeholder at the end of Section 14 for the implementer). Full accountability for every accepted technical spec remains with the lead agent.

---

## 3. Required Technical Spec Structure (14 Sections and Readiness Criteria)

A ready-to-use document template is provided in `references/template-spec.md`. All 14 sections with the exact headings below **are mandatory in every technical spec**. If a section is objectively inapplicable to the task, keep the heading and write `Not applicable — <one-line rationale>`; empty sections and omitted headings are forbidden. Where the technical spec is written and how the task is recorded (in a repository directory, in an issue-tracker ticket, or in the chat response) is governed by project rules (`references/sources-of-truth.md`).

**Line-length hygiene:** follow the target project's formatting rules, and by default keep every line of a technical spec (including table cells and list items) at or under **1,000 UTF-8 bytes (~500 characters)**, splitting large items into sub-bullets or separate lines (preventing truncation in file-reading tools and documentation lint gates).

1. **Metadata** — populated with: task/ticket ID per project convention (or a short identifier if tasks are unnumbered), title, stage/milestone (or `not set`), architectural layer/component, list of dependency task IDs (or `none`), source (source task ID, audit finding numbers, or requirement section/stakeholder request), working branch (per project VCS convention or `not applicable` for trunk-based / non-VCS workflows).
2. **Goal and Out of Scope** —
   - for an atomic task: the goal is **a single sentence without an "and"** joining two distinct goals;
   - for a bundled task (combining several cohesive refinements or review findings): a concise umbrella sentence on the "Goal" line followed by a numbered list of all included items `1..N` **on separate lines beneath it** (packing all items into one giant paragraph is forbidden);
   - "Out of Scope": **at least two explicit exclusions** stating which task/stage they are deferred to (or why they are outside the scope of work).
3. **Canonical Sources** — exact references (down to section, file, or line) to the specification, data schema, architectural rules, mockup/prototype and screen block (when UI mockups exist), plus documentation/contracts of all affected modules (mark any new module as `to be created`). If the repository has no external docs, reference canonical code/configuration files verified in Step 2.
4. **File Manifest** — a table `Path | Action (create / modify / delete) | Purpose` exhaustively covering **all** touched files: production code, DB models and migrations, configurations, public export / DI-registration points, and test files. Paths must be verified against the actual project tree and module-boundary rules. (Administrative agent task logs/memory files excluded from code scope by project-specific rules are omitted from the manifest.)
5. **Contracts** — exact function/method signatures, interfaces, types, validation schemas, DTOs (without method bodies); all constants with exact values and units; for HTTP/RPC/messages — method/channel, route/topic, input schema, response schema, status codes, and error codes; names follow stack and project conventions.
6. **Algorithm** — numbered steps for every non-trivial operation: validation and authorization check order, lock acquisition order, exact DB transaction boundaries, what is moved outside the transaction and why, rollback and compensation points, and behavior under concurrent calls.
7. **Invariants and Edge Cases** — a table `Input / condition | Expected result | Rationale` covering empty/null/zero values, numeric and string range boundaries, overdraft/overflow, concurrent and duplicate calls, missing related records, and adjacent system failures.
8. **Error Contract** — for every failure branch: machine-readable error code (from the project's central error registry/enum marked `add to registry` for new codes, or if no central registry exists, the service's standard error/exception type and response code), transport status (HTTP status / gRPC status / worker retry category — retriable vs terminal), message key/text, and `details` payload without leaking internal data.
9. **Security** — list of applicable threat classes with `CWE` identifiers and a **concrete verifiable control** for each (generic phrases like "validate input" or "follow security standards" are forbidden).
10. **Performance and Limits** — algorithmic complexity of key operations, absence of `N+1` queries, upper bounds on queries/batches/pages, external call and lock timeouts, maximum payload sizes, and behavior when external dependencies (DB, cache, broker, object storage, external APIs) are unavailable.
11. **Test Plan** —
    - exact test file paths, named list of test cases (positive, boundary, concurrent, negative, and security), what is mocked and what is **forbidden to mock**, and coverage thresholds;
    - coverage target for a standard task — **100% of added and modified executable lines and branches** in files within the coverage denominator while preserving (never lowering) active project thresholds (without bloating the task by backfilling unmodified code);
    - if the designed code needs a narrow testability seam (dependency injection without weakening production safety), include that seam explicitly in Section 5 "Contracts";
    - if the newly introduced code contains an **objectively unreachable defensive branch** (foreign-OS platform branch, exhaustive type check, external DB/schema barrier invariant, transpilation artifact), the spec author must include upfront in Sections 5 and 11 a 6-field exception entry (`ID`, file and location, unreachability mechanism, proof, review trigger, date) and threshold configuration rather than leaving a coverage blocker for test acceptance;
    - it is **strictly forbidden** to include text content locks against executable code or doc comments in the test plan or AC (reading a source file inside a test and matching substrings/regexes) — test only callable behavior and contracts (static text checks are permitted solely for non-executable declarative configs, schemas, and SQL migrations — see `references/stack-matrix.md`).
12. **Anti-Patterns (Landmines)** — list of specific technical approaches forbidden in this task along with the failure mechanism (including applicable lessons from past project incidents/bugs and existing code traps uncovered in Step 2).
13. **Acceptance Criteria** — numbered list of acceptance criteria where **every** item is verified by a concrete terminal command (typechecker/compiler, linter, targeted test run, migration/contract check) or an unambiguously observable system/screen state.
14. **Resolved and Open Questions** —
    - `Resolved Questions`: architectural and product decisions made, citing the ADR, audit finding, or stakeholder answer and date;
    - `Open Questions`: **strictly `None` (empty)** for any technical spec handed off for implementation — a non-empty subsection blocks task handoff;
    - `Completion Record`:
      - when creating a technical spec, **always append an empty placeholder at the end of Section 14 for the developer to fill in** with the standard note `_Not filled in — to be completed by the implementer after task implementation and acceptance._`;
      - after implementation and acceptance, the implementer records the completion record here per project rules (acceptance date, branch and final commit/PR, test and quality gate results, actual file manifest expansions, review/testing findings and their outcomes; or on the ticket card per project convention when tasks are tracked in an issue tracker), after which the technical spec becomes immutable.

---

## 4. Pre-Handoff Self-Check Checklist

Verified by the spec author across all 15 items before handing off the task. Any "no" answer requires refining the spec or halting until the blocker is resolved:

1. **Open questions are empty and the "Completion Record" placeholder exists:** the technical spec contains zero instances of `TBD`, "to clarify", "at developer's discretion", or "pending confirmation: A or B", and Section 14 ends with an unfilled "Completion Record" block for the developer to complete after acceptance.
2. **File manifest is exhaustive:** includes production code, migrations, configs, public export / DI-registration points, tests, and fixtures; for any modified shared contract/function, the manifest was assembled via a full codebase search across all definitions, consumers, tests, and doc comments.
3. **Data model backs all contracts:** every field of every DTO/response either exists in the DB schema or is added by this same task.
4. **Code reality is verified:** all referenced existing files, methods, tables, scripts, and packages were actually located in the repository (never copied on faith from stale documentation).
5. **Cross-cutting rules are linked, not pasted:** shared project standards/conventions/ADRs are not copied verbatim into the technical spec; local deviations are explicitly justified.
6. **No SSOT (Single Source of Truth) duplication:** the DB schema and stack config are not restated in full — only modified/target elements and exact references are shown.
7. **Edge cases include rationale:** every row of the Section 7 table has a populated "Rationale" column.
8. **Security controls are concrete:** every applicable threat class specifies a `CWE` ID and an exact technical control rather than a generic principle.
9. **Landmines are listed:** Section 12 captures real traps in touched code and applicable precedents from past project failures.
10. **AC are measurable:** every acceptance criterion specifies an exact verification command or observable result.
11. **Test plan is executable and honest:** listed tests run with the project's standard test runner (if none exists, setting it up is listed in task dependencies); there are no text content locks against code source files or comments; testability seams and 6-field entries for objectively unreachable defensive branches are designed upfront (leaving no coverage dead-end for implementation or QA).
12. **Module documentation is accounted for:** if the project maintains a module registry, every manifest path maps to its module and those modules' contracts appear in "Canonical Sources" (any new module is marked `to be created`).
13. **Terminology is consistent and line lengths are compact:** entity names, fields, environment variables, and error codes match code and contracts character for character; no line in the technical spec exceeds the project's line-length limit (default ≤ 1,000 UTF-8 bytes / ~500 characters — long items in "Goal" and "Resolved Questions" are split onto separate lines or sub-bullets).
14. **Cross-cutting risks are closed via audit:** if the task touches a high-consequence cross-cutting property, Section 5 has been executed and its findings consolidated and verified.
15. **For batch spec design:** verified zero duplicate tasks and zero silent file-manifest overlaps across tasks in the batch, and confirmed all source finding items are covered without loss.

---

## 5. Large-Scale Cross-Cutting Property Audit

A property or invariant whose correctness cannot be proven within the boundaries of a single module must never be checked by casual spot-reading in a single context window: reading an entire large repository overflows context, while spot-checking leaves blind spots. (This section applies when verifying a specific cross-cutting property while designing a technical spec or an architectural rule.)

### When an Audit Is Mandatory

An audit is mandatory when **all three** conditions hold simultaneously: **(A) the property is cross-cutting** AND **(B) the cost of a miss is high** AND **(C) the surface spans > ~15 files across modules, OR the property has already caused an incident/regression, OR no complete inventory of check points exists**.

- **(A) The property is cross-cutting** (any one suffices):
  1. Correctness depends on consistency across ≥ 2 modules or layers (HTTP/RPC API, background workers/queues, DB, external storage, cache, client, configuration).
  2. Spans a data lifecycle (`create → update → archive/delete → purge/restore`) where different phases execute in different components.
  3. A single module's tests and contract cannot prove the property — failures emerge at seams, under concurrent races, in background jobs, or during partial network failures.
  4. The property is an accounting invariant shared with an external system (object storage, payment gateway, queue, quota, access permissions) susceptible to silent drift.
- **(B) The cost of a miss is high** (any one suffices):
  1. Irreversible data loss or corruption.
  2. Unbounded growth of external resource consumption or direct monetary cost.
  3. Bypassing a rate limit, quota, billing rule, or access-control / tenant isolation boundary.
  4. Breaching security, privacy, or an explicit user-facing promise (e.g., "your data has been deleted").
  5. Silent accounting drift between recorded state and reality (DB counter ↔ actual DB rows ↔ objects in external storage).

> The examples above are illustrative. Any doubt is resolved in favor of running the audit; concluding "the property is not cross-cutting" is permitted only with an explicit written justification in the report explaining why it is fully provable inside a single module.

### When a Large-Scale Audit Is Not Triggered

- Subagent auditing is skipped when: (1) the property is fully provable within a single module via its tests and contract; (2) the task is local and its file manifest is already known; (3) an exact list of all check locations is already recorded in project standards, the technical spec, or a findings registry — in these cases, verify the code directly within the manifest.
- If the property is cross-cutting and critical, yet the codebase is small (≤ ~15 files), run the audit without spawning subagents, but **strictly with a coverage matrix, `file:line` citations, and a findings registry**.

### Organizing and Running the Audit

1. **Coverage matrix — BEFORE starting checks (always mandatory):**
   - When the module inventory is unknown, run surface reconnaissance first (Section 2).
   - Build a `module / risk surface × property checklist item` matrix. Assign every cell to an auditing domain or explicitly mark it `out of property scope (<rationale>)`. An omitted or forgotten cell (e.g., a search route or batch import) is an audit defect.
2. **Partitioning into independent read-only domains:**
   - On a large codebase (> ~15 files across modules), the number of auditor subagents equals the number of non-overlapping domains in the coverage matrix (**minimum 2** for independent conclusions; no upper cap — when many domains exist, launch in waves of 4–6 and consolidate the matrix after each wave). Split a large domain by risk surfaces (upload, delete/purge, background jobs, accounting/quotas, access control, client) rather than mechanically by file count.
   - Reinforce any critical domain with a **second independent verifier subagent** to double-check critical (`S1`) findings.
   - **Selecting subagent type and respecting the harness model:** by default, invoke the `architect` subagent in strict `read-only` mode for domain auditing and `S1` verification (awaiting results per the harness model — synchronously or via background notification without `sleep` polling).
   - **If the `architect` subagent is absent in the current harness:** the primary agent uses an **equivalent available subagent** (`general` / `general-purpose`, `Plan`, or the harness's built-in analytical child agent), explicitly specifying in its prompt the auditor role, property checklist, domain boundaries, and a prohibition on any file edits, commits, or migrations.
   - *Ultimate fallback (if the harness does not support subagents, or the current agent is itself running as a child subagent with nesting capped at `depth = 1`, or the repository has ≤ ~15 files):* execute the audit sequentially domain by domain strictly across every cell of the pre-built coverage matrix without skipping a single row.
3. **Evidence-based format for every finding:**
   - Strictly an exact `file:line` reference (line range) + a concrete failure/invariant-violation scenario. Any claim lacking `file:line` receives status `needs verification` and never counts as a confirmed finding.
4. **Consolidation and post-audit verification:**
   - Re-verify every critical (`S1`) finding by directly reading the cited source lines; discard unconfirmed hypotheses.
   - Deduplicate cross-domain findings into a **unified findings registry** with severity (`S1 Critical` / `S2 High` / `S3 Medium` / `S4 Low`) and an **unambiguous resolution type** per item: `cross-cutting rule (standard/ADR)` | `remediation task` | `product decision fork (question for stakeholder)` | `accepted limitation (with compensating control)`. Blending a product decision fork ("deduct quota here vs. in the worker") into a prescriptive recommendation without explicitly flagging the fork is forbidden.
   - Always include the completed coverage matrix in the final report (`domain × checklist item`: `finding #N` / `verified, no issues` / `out of property scope — reason`). Zero cells may remain open. Report template in `references/template-report.md`.

### Context Protection and Audit Failure Signal

- **Context protection:** protect the lead agent's context window via the subagent report format (table + "verified, no issues" + top 3–5 most dangerous risks, 1–2 pages total with no code dumps or documentation summaries) and the unified findings registry: subagents read code in their own context, while the lead agent spot-reads code only to verify `S1` findings.
- **Audit failure signal:** having to re-audit the same property or discovering a "missed spot" after manual review triggers a root-cause review of why a full coverage matrix was not built or domain-partitioned auditing was skipped.

---

## 6. Countering Common Rationalizations

| Excuse Under Pressure | Reality and Mandatory Action |
|---|---|
| "The tech lead wants a quick 5-minute technical spec without bureaucracy; the developer can figure out details by analogy" | A "quick spec by analogy" turns into hours of code-review rework and production bugs. Conciseness comes from tight, zero-fluff writing inside all 14 sections — never from dropping sections or algorithms. |
| "I'll issue the technical spec now with safe defaults marked *(pending confirmation)* or park the question in a draft" | Technical specs with conditional branches like `*(or 409 per tech lead decision)*` and deferred questions block development. Do not defer — ask the stakeholder a single batch of questions with options and `(Recommended)` first, get the answer, and issue a clean technical spec with empty "Open Questions". |
| "`architecture.md` already says the method and column exist — no need to spend steps reading code" | Documentation regularly lags behind code. Every file, method, type, and DB column in a technical spec must be verified by directly searching/reading current code in Step 2. |
| "The stakeholder asked for a quick look at accounting drift without tables or extra formalism" | Without a `module × checklist` coverage matrix and exact `file:line` references, adjacent entry points (search, import, worker retries) get missed and product decision forks get disguised as advice. Write a compact 1–2 page report, but include the full coverage matrix, `file:line` citations, and resolution registry. |
| "Let's verify the required call exists using a regex against the source file text in a test" | Text content locks against executable code and comments are brittle and prove zero runtime behavior. Include only behavioral and contract tests in the test plan. |
| "I'll write all 8–12 technical specs of the batch myself in one context window / rubber-stamp the subagent's spec" | Writing a large batch in one window dilutes depth toward the end of the list, while rubber-stamping subagent specs lets broken manifests and file collisions slip through. For ≥ 5 specs, delegate 1–2 specs per subagent, then personally verify every manifest, high-risk contract, and the overlap matrix. |
| "I'll bundle backfilling tests for all uncovered files across different packages into one umbrella task" | Mixing mocks, fixtures, and coverage thresholds from unrelated subsystems will overflow the implementer's context window. Slice retrospective coverage tasks along single-module boundaries (1–3 files per task), and extract the final global threshold bump into a separate closing task. |

### Red Flags — STOP IMMEDIATELY

- You are about to hand off a technical spec containing even a single unresolved question or `TBD` / `to clarify` / `pending confirmation` marker, or defer a question instead of immediately asking the stakeholder and closing it.
- You copy a method, table, or column name from documentation or the user prompt without opening the actual model/service file in code.
- You omit any of the 14 technical spec sections or leave a heading without `Not applicable — ...` justification.
- You write full modules of executable production code inside the technical spec instead of contracts (signatures/types/schemas) and step-by-step pseudocode.
- You deliver cross-cutting audit results without a full repository module coverage matrix or without exact `file:line` citations.
- You draft a batch of ≥ 5 substantial technical specs in a single context window when subagents are available, delegate decomposition/numbering to subagents, or accept a subagent's technical spec without checking its manifest and the overlap matrix.

---

## Skill Reference Materials (`references/`)

- `references/sources-of-truth.md` — universal discovery order for requirements, DB schemas, contracts, architectural rules, and incident logs in any repository (plus fallback rules when they are absent).
- `references/stack-matrix.md` — construct matrix across ecosystems (`JS/TS`, `Python`, `Java/Kotlin`, `.NET`, `Go`, `Rust`, `PHP`, `Ruby`): schemas and contracts, DB migrations, transactions and locks, export and DI points, test runners, boundary for permitted static checks, and AC commands.
- `references/template-spec.md` — self-contained task technical spec template (14 required sections + "Completion Record" placeholder).
- `references/template-recon.md` — `read-only` surface reconnaissance inventory template.
- `references/template-report.md` — coverage matrix and report template for a large-scale cross-cutting property audit.
