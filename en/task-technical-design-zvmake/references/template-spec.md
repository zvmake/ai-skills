# Self-Contained Task Technical Spec Template (14 Required Sections)

Ready-to-copy structure when executing `SKILL.md` (Sections 2–4). If the target project enforces extra metadata fields or formatting rules (such as a line-length limit), retain all 14 required sections below while honoring the project's constraints.

> All 14 headings are mandatory. If a section is inapplicable, keep the heading and write: `Not applicable — <one-line reason>`. Never hand off a technical spec to development if the "Open Questions" subsection in Section 14 is non-empty or the "Completion Record" placeholder block is missing.

```markdown
# <Task ID> — <Concise Task Title>

## 1. Metadata
- **ID:** `<Task/ticket ID in project format>`
- **Title:** <Concise title>
- **Stage / milestone:** <stage/release or "not set">
- **Layer / component:** <e.g., backend/documents, api + worker, frontend/checkout>
- **Dependencies:** <list of task IDs or "none">
- **Source:** <source task ID, audit finding numbers, or requirement section / stakeholder request>
- **Working branch:** `<branch name per project convention or "not applicable">`

## 2. Goal and Out of Scope
- **Goal:** <One crisp sentence without an "and" joining separate goals (for a bundled task — a short umbrella sentence, with included items 1..N listed on separate lines below)>.
  1. <Bundled task only: included item 1 — on its own line>.
  2. <Bundled task only: included item 2 — on its own line>.
- **Out of Scope:**
  1. <Exclusion 1 — which task/stage it belongs to or why it is out of scope>.
  2. <Exclusion 2 — which task/stage it belongs to or why it is out of scope>.

## 3. Canonical Sources
- <Exact references to sections/lines of the specification, DB schema, architectural rules, affected module contracts, UI mockups, or verified reference code files>.

## 4. File Manifest

| Path | Action | Purpose |
|---|---|---|
| `<path/to/file>` | create / modify / delete | <brief purpose of changes in this file> |

## 5. Contracts
<Exact function/method signatures, types, interfaces, validation schemas, DTOs without method bodies; exact values and units for all constants; for endpoints/messages — method, route/channel, request schema, response schema, status codes>.

## 6. Algorithm
1. <Step-by-step pseudocode for each non-trivial operation>.
2. <Validation order and canonical lock acquisition order>.
3. <DB transaction boundaries: what stays strictly inside the transaction, what moves outside (network, S3, queues) and why, rollback points, and behavior under concurrent calls>.

## 7. Invariants and Edge Cases

| Input / situation | Expected result | Rationale |
|---|---|---|
| <empty / null / zero value, range boundary, duplicate or concurrent call, missing related entity> | <exact status / data state> | <why this exact behavior is required> |

## 8. Error Contract

| Failure condition | Error code / type | Transport status / retry category | Message / `details` payload |
|---|---|---|---|
| <failure branch> | `<ERROR_CODE or exception type>` (if registry exists: existing / add to registry) | <HTTP status / gRPC code / terminal vs retriable> | <message key or text without leaking internal details> |

## 9. Security
- **`CWE-<number>` (<threat class>):** <concrete verifiable technical control in code/query/schema>.

## 10. Performance and Limits
- **Complexity and queries:** <algorithmic complexity, absence of N+1 queries, indexes used>.
- **Limits and batching:** <maximum payload, page, and batch sizes>.
- **Timeouts and resilience:** <external call/lock timeouts and exact behavior when DB, cache, storage, or an external API is unavailable>.

## 11. Test Plan
- **Test files:** `<exact paths to test files>`
- **Mandatory test cases:**
  1. `<case_1_name_or_scenario>` — <what it verifies>.
  2. `<case_2_name_or_scenario>` — <boundary / concurrent / negative / security scenario>.
- **Isolation and mocking rules:** mocked — <list>; forbidden to mock — <list>.
- **Coverage thresholds:** <100% of added and modified executable diff lines/branches in the denominator (or target files in a coverage task), active project thresholds not lowered, zero unregistered suppression pragmas; if objectively unreachable defensive branches exist — 6-field table (ID, location, mechanism, proof, trigger, date); zero text content locks against source code>.

## 12. Anti-Patterns (Landmines)
- **Forbidden:** <specific flawed approach> — **Reason:** <failure scenario / past incident precedent / existing code trap>.

## 13. Acceptance Criteria
1. <Typecheck / compile / linter command> exits with code `0`.
2. <Test runner command> exits with code `0`, with all Section 11 test cases green.
3. <Observable functional / contract / UI outcome with exact parameters>.

## 14. Resolved and Open Questions
- **Resolved Questions:**
  - <Concise decision in 1–2 sentences (≤ 1,000 UTF-8 bytes per line; move details into sub-bullets) — link to ADR / stakeholder answer / audit finding, date (or "None")>.
- **Open Questions:** None.
- **Completion Record:** _Not filled in — to be completed by the implementer after task implementation and acceptance (acceptance date, branch and final commit / PR, verification and quality gate results, actual file manifest expansions, review/testing findings and their outcomes — per project rules)._
```
