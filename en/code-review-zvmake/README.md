# code-review-zvmake

A universal skill for deep static and architectural code review of changes (`git diff` of a branch, PR/MR, or commit) across any tech stack and programming language (JavaScript/TypeScript, Python, Java/Kotlin, .NET, Go, Rust, PHP, Ruby, etc.). The skill is not tied to any specific project: the agent discovers requirements, contracts, and standards in the repository itself and in the prompt, and if none exist, applies generally accepted engineering practices and explicitly states this in the report.

The skill combines a two-axis verification model (**`Spec & Contracts`** + **`Architecture, Reliability & Standards`**), Google Engineering Practices, Clean Architecture / SOLID / DDD principles, a concurrency and fault-tolerance audit, test discriminative power checks, and Martin Fowler's catalog of 12 classic code smells (_Refactoring_).

## Suitable Use Cases

* Reviewing a branch, PR/MR, commit, or provided diff before merging.
* Re-reviewing after fixes (delta from the last reviewed SHA with regression checks).
* Operating as a reviewer subagent in a multi-agent development workflow.

## Key Features

1. **Two independent verification axes in a single session (without spawning extra subagents):**
   - **Axis 1 — `Spec & Contracts`:** completeness of requirements and Acceptance Criteria (AC) implementation, fidelity of public contracts and schemas, absence of `scope creep`, backward compatibility, and seam integrity (blast radius).
   - **Axis 2 — `Architecture, Reliability & Standards`:** module and layer boundaries, edge cases and data invariants, concurrency (TOCTOU, deadlocks, guaranteed resource release), performance (`N+1`, query limits, pagination cursors), test quality (Zero-Trust toward mocks and weak assertions), documentation comments, and Fowler's 12 code smells.
2. **Project and stack independence:**
   - Sources of truth (technical specs, API contracts, DB schema, coding standards, module boundary rules, reporting guidelines) are discovered via a universal search order; repository-specific rules take precedence over general heuristics.
   - Stack-specific constructs (suppression directives, type-system bypasses, resource release idioms, DI and exports, weak assertions, DBMS specifics) are organized into an ecosystem matrix.
3. **Exhaustive first-pass completeness (Single-Pass Completeness):**
   - The agent reviews the entire diff end-to-end (including all tests, fixtures, and documentation comments) and delivers the complete list of findings right in the first round.
4. **Pure static audit without wasting time in the terminal:**
   - The agent operates via read-only `git` commands and built-in `grep`/`read` tools (with `offset`/`limit`), without running compilers, linters, test runners, or builds.

## Getting Started

1. Specify what to review: a branch, PR/MR, commit, or comparison base (`review since develop`). If no base is specified, the agent determines it from the repository or asks for clarification.
2. Whenever possible, provide the requirements: a technical spec, issue link, or PR description. Without them, Axis 1 is verified against the stated intent of the changes.
3. For a re-review, let the agent know that fixes have been applied — it will check the delta and the full diff for regressions.

## Report Structure

* **Verdict** `APPROVED` / `REJECTED` / `PENDING`, reviewed HEAD, comparison base, tech stack, and sources of truth used.
* **Status of each axis** (`PASS` / `FAIL`) and verification of mechanical scope expansions.
* **Blocking findings** of `Critical` / `High` / `Medium` / `Low` severity with axis, source (`implementation error` / `requirements/standard defect`), `file:line` reference, summary, and recommendation.
* **Status of previous-round findings** (`[RESOLVED]`) and **observations** that do not block the verdict (`[NEW]` / `[KNOWN]`).

## Files

* `SKILL.md` — workflow rules, operational boundaries, step-by-step process, checklists for both axes, severity classification, and report template.
* `references/sources-of-truth.md` — universal search order for project requirements, contracts, standards, and process guidelines, conflict resolution priority, and fallback actions when missing.
* `references/stack-matrix.md` — ecosystem matrix of stack-specific constructs corresponding to checklist items.

## Installation

Place the entire `code-review-zvmake` folder (`SKILL.md`, `README.md`, `references/`) into your AI agent's skills directory (for example, `~/.agents/skills/code-review-zvmake/` or `~/.claude/skills/code-review-zvmake/`).

## Limitations

* **Analysis only:** the agent does not modify code, change git state, or post comments to a PR/MR without an explicit request.
* **No tool execution:** compilation, linting, and test results are not verified by running tools; CI logs provided by the user are factored in as input.
* **Source dependency:** the accuracy of Axis 1 depends on the completeness of the provided requirements; when absent, this is explicitly noted in the report.
