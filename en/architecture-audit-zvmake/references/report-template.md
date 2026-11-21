# Output Audit Report Templates (Two Layers)

The deliverable of an architectural audit is **always split into two layers** so the stakeholder gets a clear decision-making picture free of code and jargon, while the engineering team retains exact `file:line` coordinates and the coverage matrix for downstream task specification.

**Line-length hygiene:** keep every single line (including table cells and finding bullets) no longer than **1,000 UTF-8 bytes (~500 characters)**.

---

## Layer 1. Human-Readable Chat Report (Decision Brief for the Stakeholder)

**Strict language rules for Layer 1:**
- Understandable to an executive or product owner **without reading code**: zero paths like `app/services/foo.py:42`, private function/class names, regular expressions, raw SQL constructs (`SELECT ... FOR UPDATE`), or internal exception types (`TypeError`, `NaN`). Referring to **public product concepts** (screen names, user roles, backup operations, or user-facing CLI flags when the product itself is a developer tool) is natural and expected.
- Speak in terms of the domain and real-world impact on users, data, money, and operations: instead of *"in `OrderService.get_order_by_id` there is no `tenant_id` filter"*, write *"An order can be viewed by ID from another customer's account"*; instead of *"N+1 query in a loop without `LIMIT`"*, write *"Opening the list loads the customer's entire order history at once and runs a separate database query for every row"*.
- Preserve the **exact 12-row summary table structure** and the three-part format for every finding (`Finding — Impact and Risks — What Needs to Be Done/Fixed`). Every row marked `yes` in the table must be backed by at least one finding in the `#1..#n` list (and conversely, no finding may contradict a row marked `no`).
- Sort findings from the most dangerous (data loss, financial impact, security, system outage) down to moderate and minor ones. Whenever a remediation option changes user-facing business behavior or feature scope, append the tag **`[Stakeholder Decision Required]`** with concise options.

### Layer 1 Template (Output in Chat)

```markdown
## Verification Summary

- **Verified live:** <briefly without jargon: e.g., executed the test suite and direct full-module coverage measurement / or state that the test runtime was unavailable and verification was performed statically against code and configuration>.
- **Overall result:** confirmed findings — `<N>` (critical: `<X>`, significant: `<Y>`, minor: `<Z>`). Previously documented active project constraints were not counted as new issues.

## 1. Summary Across Audit Axes

| Audit Item | Issues Found (yes / no) |
| :--- | :---: |
| Scope and deviations: incomplete work | yes / no |
| Scope and deviations: overengineering | yes / no |
| Scope and deviations: drift from requirements | yes / no |
| Contracts and API | yes / no |
| Architectural cleanliness | yes / no |
| Non-functional requirements: performance | yes / no |
| Non-functional requirements: scalability | yes / no |
| Non-functional requirements: security | yes / no |
| Non-functional requirements: error handling | yes / no |
| Non-functional requirements: memory leaks | yes / no |
| Technical debt: workarounds, hardcoding, or anti-patterns | yes / no |
| Technical debt: uncovered code | yes / no |

## 2. Findings List

### Critical and Significant
- **#1.** <Plain-language summary of the issue>. — **Impact and risks:** <what happens to users, business, data, or stability>. — **What needs to be done/fixed:** <concrete action; if there is a business fork, add `[Stakeholder Decision Required]` and options>.
- **#2.** <Issue summary>. — **Impact and risks:** <consequences>. — **What needs to be done/fixed:** <action>.

### Minor and Technical Debt
- **#k.** <Issue summary>. — **Impact and risks:** <consequences>. — **What needs to be done/fixed:** <action>.

## 3. Test Coverage and Review of Past Constraints

- **True coverage picture:** <actual percentage across all production code vs. what settings claim; whether coverage is enforced automatically on every project check; how many modules were dropping out of calculation>.
- **Test quality:** <whether empty "tests for the sake of coverage" or brittle source-text checks exist; whether critical user journeys are covered>.
- **Review of previously recorded constraints (coverage exclusions and project/architectural/package constraints):**
  - *Ready to remove or revise (condition/trigger already met — volume threshold crossed, dependency patch released, code changed):* <plain-language list or "none">.
  - *Improperly recorded (missing reason, proof, or review condition, wording broader than reality, or hidden in code without an entry):* <list or "none">.
  - *Remain validly active:* <briefly how many and why, or "none">.

## 4. Technical Report for Downstream Task Specification

<Option A — if the non-code artifacts directory is defined in project rules:>
The detailed Technical Evidence Registry with exact code locations (`file:line`), the audited module matrix, and measurement details has been saved to `<path to file>`.

<Option B — if project rules DO NOT specify where to store reports and non-code artifacts:>
A detailed Technical Evidence Registry with exact locations for all findings (`file:line`), the audited module matrix, and an item-by-item review of coverage exclusions has been prepared — **it is essential for fast, accurate downstream specification of remediation tasks**. Project rules do not yet specify a location for such documents: which project directory should the technical audit report be saved to?
```

---

## Layer 2. Technical Evidence Registry (Evidence Registry for Engineers and AI Agents)

Saved to the non-code artifacts directory defined by project rules (or after the stakeholder answers the prompt in Option B).

### Layer 2 Template (Saved to a Project Documentation File)

```markdown
# Architectural Audit Technical Evidence Registry (<date>)

## 1. Audit Metadata and Credibility Boundaries
- **Audited commit / branch:** `<SHA / branch>`
- **Technology stack:** `<language, frameworks, DB, test runner, and coverage tool>`
- **Inspected requirement and rule sources:** `<list of project documents read, or note that none exist>`
- **Commands executed live (read-only):** `<exact commands and exit codes>`
- **Not executed (verified statically and why):** `<list, e.g., E2E / load-testing environment>`

## 2. Audit Coverage Matrix (Domain × 12 Axes)

Legend: `#N` — finding numbers; `OK` — audited, no issues found; `N/A` — axis not applicable to domain.

| Domain / Stream (Paths) | 1.1 Incomplete | 1.2 Overeng | 1.3 Req. Drift | 2.1 Contracts | 3.1 Cleanliness | 4.1 Perf | 4.2 Scale | 4.3 Sec | 4.4 Errors | 4.5 Memory | 5.1 Debt | 5.2 Tests |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `<Domain 1 (code + tests)>` | | | | | | | | | | | | |
| `<Domain N (code + tests)>` | | | | | | | | | | | | |
| `Requirements, docs, and project constraints` | | | | | | | | | | | | |
| `Coverage, denominator, and ignore pragmas` | | | | | | | | | | | | |

## 3. Evidence Registry of Findings (Maps 1-to-1 to #1..#n in the Stakeholder Report)

| # | Severity (`S1`–`S3`) | Audit Axis | Exact Location (`file:line`) | Technical Essence and Failure Scenario (`CWE` for Sec) | Resolution Type (`fix` / `cross-cutting rule` / `product decision fork`) | Exact Engineering Action |
|---|---|---|---|---|---|---|
| 1 | `S1` | `4.3 Sec` | `path/to/file:NN-MM` | <details> | `fix` | <what to change in contract/code/tests> |

## 4. Detailed Test Coverage Audit and Constraint Review (5 Layers)

- **Configuration and denominator:** <config file, coverage provider, metrics, which production files were dropping out of the denominator, whether the coverage gate is wired into the main check script and CI>.
- **Actual full-denominator measurement:** <per-module table: lines / branches / functions / uncovered files>.
- **Item-by-item reconciliation of the constraint registry and all inline `ignore` pragmas in code:**

| Source (`registry ID` / `unregistered pragma`) | `file:line` | Review Status (`remove — trigger met` / `record defect — missing proof or trigger` / `unregistered pragma` / `validly active`) | Code-Based Justification |
|---|---|---|---|
| `EX-01` | `path/to/file:NN` | `remove — trigger met` | <fact in code> |

- **Test quality audit and disabled cases (`skip`/`only`):**
  - *Disabled or focused tests (`skip` / `only` / `fixme` / `xfail`):* `<file:line list or "none">`
  - *Defective tests (empty / mock-call-only / source-text regexes):* `<file:line list>`
  - *Legitimate contract and scenario locks (preserve):* `<file:line list>`
  - *Integration and E2E scenario gaps on critical paths:* `<list>`

## 5. Review of General Project, Architectural, and Package Constraints (Non-Coverage)
- **Fired triggers (action required):** `<constraint → actual measurement/version → action, or "none">`
- **Narrowed / clarified based on verification:** `<list or "none">`
- **Verified and remain validly active:** `<list confirming the trigger has not been met>`

## 6. Audited Clean Zones (Positive Evidence)
- `<Domain / invariant>` — how verified (`file:line`, measurement, linter rule).

## 7. Hypotheses Dismissed During Verification
- `<Hypothesis>` — why rejected after checking code/measurements (prevents false re-opening in future audits).
```
