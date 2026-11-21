# architecture-audit-zvmake

A universal, self-contained skill for conducting a rigorous architectural audit of a project's current state. Works with any technology stack (`JavaScript/TypeScript`, `Python`, `Go`, `Java/Kotlin`, `.NET`, `Rust`, `PHP`, `Ruby`, etc.), in any repository, and in any AI harness (`OpenCode`, `Claude Code`, `Codex CLI`, `Gemini CLI`, `Copilot CLI`, `Cursor`, `Windsurf`, `Cline`, `Aider`, etc.).

The skill is not tied to any specific documentation structure: requirement sources, database schemas, contracts, and past constraints are automatically discovered in the repository, and when absent, the audit relies on actual code, build configurations, and the user's request.

## Intended Use Cases

* Periodic full architectural audits of a project on user request.
* Independent verification of how actual implementation aligns with business requirements, API contracts, and architectural layer boundaries.
* Deep audits of non-functional risks: performance, scalability, security (`Zero Trust`, `IDOR`, database privileges, secret leaks), error/race handling, and memory leaks.
* Review of technical debt, honesty of test coverage measurement (striving for `100%` of reachable production code via `ratchet` mechanics), test quality, and current validity of previously recorded coverage exclusions.

> **Clear scope boundary:** this skill **only conducts the architectural audit and produces the report**. Decomposing findings into tasks and writing detailed technical specifications are performed separately outside the scope of this skill.

## Key Features

1. **Two-layer deliverable (for humans and for downstream engineering):**
   - **In chat for the stakeholder (Decision Brief):** a clean, human-readable report free of code and technical jargon — a verification summary, a 12-axis summary table (`yes / no`), a prioritized list `#1..#n: Finding — Impact and Risks — What Needs to Be Done/Fixed` (explicitly highlighting product decision forks), and a summary of test coverage and constraints.
   - **Technical Evidence Registry (Evidence Registry):** saved to project documentation according to repository rules, storing the `domain × 12 axes` matrix, exact `file:line` coordinates, live measurement results, an item-by-item review of `ignore` pragmas, and dismissed hypotheses — so downstream task specification never has to re-traverse the codebase.
2. **Subagent stream matrix and lead auditor context protection:**
   - Eliminates both blind spots and context overflow for the lead architect: reading any large volumes of information — domain code and tests, detailed specifications, package configs, all `ignore` pragmas, and raw test coverage dumps — is delegated to subagents (parallel static subagents for domains and requirements + one dedicated subagent for cross-cutting coverage auditing and `read-only` measurements).
   - Each subagent returns a dense evidence-backed summary without code dumps and without truncating real findings (including the domain's external seams), while the lead auditor reconciles cross-domain seams, spot-checks significant findings by `file:line`, and compiles the final report.
3. **Balanced 5-layer test coverage audit model:**
   - Uncovers "dormant gates" (where the verification script never runs coverage), untested files dropping out of the denominator, wholesale exclusion of input `DTO`s/schemas containing validation, phantom transpiler branches, "silent" unregistered coverage suppression pragmas, and stale constraints whose review triggers have already fired.
   - Filters out empty "tests for the sake of coverage" (bare mock-call assertions that never check return values or state) and brittle regexes against source code text, while **protecting from false rejection** valuable contract locks for routes, validation schemas, API serialization, and money/date/error calculation rules.

## Skill Files

* `SKILL.md` — core workflow: `read-only` boundaries and separation from task specification writing, the 12 mandatory audit axes, and the 6-step workflow with subagents and live measurements.
* `references/coverage-and-test-quality.md` — detailed 5-layer methodology for auditing test coverage, denominator integrity, `ratchet` mechanics, the unreachable-branch registry, review of past constraints, and test quality.
* `references/audit-checklist.md` — practical engineering checklist covering all 12 audit axes.
* `references/stack-matrix.md` — ecosystem matrix of coverage tools, full-denominator and branch flags, provider pitfalls, `ignore` pragma search patterns, and static checks (`JS/TS`, `Python`, `Go`, `Java/Kotlin`, `.NET`, `Rust`, `PHP`, `Ruby`).
* `references/report-template.md` — ready-to-use templates for the human-readable chat report and the Technical Evidence Registry.

## Installation and Recommended Harness Setup

### 1. Placing the Skill

Copy the entire `architecture-audit-zvmake` folder into your AI harness skills directory:
- **User-global:** e.g., `~/.agents/skills/architecture-audit-zvmake/` or `~/.claude/skills/architecture-audit-zvmake/`.
- **Repository-local:** e.g., `.agents/skills/architecture-audit-zvmake/` or `.claude/skills/architecture-audit-zvmake/`.
- **In environments without native `SKILL.md` support (`Cursor`, `Windsurf`, `Cline`, `Aider`, etc.):** include `SKILL.md` (keeping the `references/` folder alongside it) via project rules or context file lists.

### 2. Recommended Subagents and Harness Settings

The skill automatically adapts to the capabilities of the environment: if specialized subagents are unavailable, it uses built-in harness equivalents, and if subagents are completely unavailable or nesting is capped at `depth = 1`, it falls back to sequential traversal across the coverage matrix.

For large codebases, **configuring the following subagents in your harness is recommended**:

| Subagent Name | Recommended Model & Permissions | Role in the Audit |
|---|---|---|
| **`architect`** | Reasoning model, static `read-only` | Deep static audit of an assigned domain (domain code + tests) across all 12 axes and alignment check between requirements and implementation |
| **`qa` (or `architect` / `general`)** | Balanced / reasoning model with safe `read-only` shell command execution (no file edits) | Dedicated stream (1 instance per project): cross-cutting audit of coverage configs and denominator, exhaustive `ignore`-pragma search, review of the constraint registry, and a single live `read-only` run of coverage/static checks |
| **`explore` / `general`** | Fast / cost-efficient model, strictly `read-only` | Initial directory tree inventory for large repositories and low-token fact gathering across domains |

*Tip for multi-agent pipelines:* if the audit is invoked inside a child architect subagent (for example, dispatched by an orchestrator agent), set `subagent_depth >= 2` in your harness configuration so the architect can spawn its own parallel domain auditor subagents.

### 3. Mandatory Project-Level Rules (Storing Non-Code Artifacts)

So the agent knows where to save the Technical Evidence Registry without asking unnecessary follow-up questions (for use in downstream remediation task design), **explicitly define a rule for storing non-code project artifacts in your project instructions (`AGENTS.md`, `CLAUDE.md`, or repository guidelines)**:

1. **Storage location for non-code artifacts (audit reports, specifications, analytical notes):**
   - *In-repository:* exact directory and filename convention (e.g., `.docs/audits/YYYY-MM-DD-architecture-audit.md` or `docs/architecture/audits/`).
   - *In an external knowledge base:* target system (`Confluence`, `Notion`, `GitHub/GitLab Wiki`, etc.), space/section, and available write tool (MCP server or CLI).
2. **Storage location for the coverage constraint registry (if maintained separately):** path to the project documentation file where proven unreachable branches and their review triggers are recorded.
3. **Version control workflow:** whether a dedicated working branch should be created for the audit and whether the report should be committed locally right away or only after stakeholder sign-off.

If these rules are not specified in the project, the skill will never create directories by guesswork: the agent will output the human-readable report in chat and ask where you want the technical report saved for downstream task specification.
