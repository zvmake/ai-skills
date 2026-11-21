# task-technical-design-zvmake

A universal, self-contained skill for designing development technical specifications (technical specs), conducting pre-design surface reconnaissance, and performing large-scale cross-cutting codebase audits. Works with any technology stack (`JavaScript/TypeScript`, `Python`, `Java/Kotlin`, `.NET`, `Go`, `Rust`, `PHP`, `Ruby`, etc.), in any repository, and in any AI harness (`OpenCode`, `Claude Code`, `Codex`, `Cursor`, `Gemini CLI`, etc.).

The skill is not tied to specific project documents: sources of requirements, database schemas, contracts, and standards are automatically discovered in the repository itself, and when absent, the agent relies on actual code, stack manifests, and the user's request.

## Intended Use Cases

* Designing and writing a self-contained technical spec for a single task or a batch of tasks.
* Refining or verifying the readiness of an existing technical spec.

## Key Features

1. **Self-contained task principle and immediate closure of open questions:**
   - Eliminates vague phrasing ("by analogy", "in the standard way", "ensure idempotency" without an algorithm) and prevents handing off half-baked technical specs.
   - When product decision forks or missing inputs are discovered, the agent immediately asks the stakeholder a structured batch of questions (with options and its recommendation listed first), receives answers, and issues a technical spec with all questions closed.
2. **Strict 12-step workflow with mandatory verification against code:**
   - Every schema field, method signature, route, and file is verified against the repository's actual code, preventing stale documentation assumptions from leaking into the technical spec.
3. **Standardized technical spec structure (14 required sections) across the full task lifecycle:**
   - Covers metadata (including requirement/finding source), scope boundaries, canonical sources, file manifest, contracts without method bodies, step-by-step algorithm with transaction boundaries, edge-case table with rationale, error contract, security with CWE IDs, performance limits, an honest test plan (free of brittle regular expressions against source code), anti-patterns, measurable acceptance criteria, question status, and a closing "Completion Record" placeholder to be filled in by the developer after acceptance.
4. **Controlled delegation for large batches of technical specs (≥ 5 tasks):**
   - Decomposition, numbering, dependencies, shared contracts, the manifest overlap matrix, and acceptance stay with the lead agent, while drafting the technical specs themselves is delegated to subagents in waves of 1–2 tasks without overflowing context.

## Skill Files

* `SKILL.md` — core specification: self-contained task principle, 12-step design workflow, surface reconnaissance, backward compatibility and immutability of technical specs, delegation of batches of ≥ 5 technical specs, readiness criteria for all 14 sections, cross-cutting property audit, and countering rationalizations.
* `references/sources-of-truth.md` — universal discovery order for requirements, data schemas, contracts, standards, and incidents in any repository (plus fallback rules when they are absent).
* `references/stack-matrix.md` — ecosystem construct matrix: contracts and validation schemas, seam/export/DI files, transactions and locks, boundary prohibiting text content locks in tests, and commands for acceptance criteria.
* `references/template-spec.md` — ready-to-copy self-contained technical spec template with 14 sections (including the "Completion Record" placeholder).
* `references/template-recon.md` — `read-only` surface reconnaissance inventory template.
* `references/template-report.md` — coverage matrix and report template for a large-scale cross-cutting property audit.

## Installation and Recommended Harness Configuration

### 1. Placing the Skill

Place the entire `task-technical-design-zvmake` folder into your AI harness's skills directory.
- **Locally in a repository:** `.agents/skills/task-technical-design-zvmake/` or `.claude/skills/task-technical-design-zvmake/`.
- **In environments without native `SKILL.md` support (`Cursor`, `Windsurf`, `Cline`, `Aider`, etc.):** include `SKILL.md` (keeping the `references/` folder alongside it) via project rules or the context file list.

### 2. Recommended Subagents and Harness Settings

The skill is resilient to execution environment differences: it automatically maps missing subagents to built-in equivalents, handles both synchronous and background invocation models, and if subagents are unsupported or nesting depth is capped (`depth = 1`), falls back to a structured sequential pass (surface inventory, coverage matrix traversal, or chunked batch spec design).

For maximum analysis quality and context protection for the primary agent, **it is recommended to configure three specialized subagents in your harness**:

| Subagent Name | Recommended Model and Permissions | Role Within the Skill |
|---|---|---|
| **`explore`** | Fast model, strictly `read-only` (file search and read tools only, no file edits or mutating shell commands) | Rapid inventory of the change surface and contract consumers |
| **`general`** | Balanced / frontier model, `read-only` during reconnaissance | Cross-checking specification requirements, documentation, and actual code state across multiple modules |
| **`architect`** | Frontier reasoning model, no permission to modify production code or administrative registries (during batch spec design — write access only to assigned technical spec files) | Independent domain audits against the coverage matrix, architectural interpretation of complex contracts, and delegated technical spec authoring |

*Additional recommendation for multi-agent pipelines:* if the skill is invoked not only by the primary agent, but also inside a child architect subagent (spawned by an orchestrator or developer), and your harness supports configuring subagent nesting depth (e.g., `subagent_depth >= 2`), enable nesting — otherwise the child agent will run reconnaissance and audits in single-threaded fallback mode.

### 3. Required Project-Level Rules (Storing and Recording Tasks and Technical Specs)

The skill is intentionally decoupled from specific paths or issue trackers, since tasks and technical specs may live either in the repository filesystem or in external issue-tracking systems. So the agent knows where to store design outputs without unnecessary prompts, **specify in your project instructions (`AGENTS.md`, `CLAUDE.md`, or the repository's process guidelines)**:

1. **Where tasks and technical specs are stored:**
   - *Filesystem:* exact directory for detailed technical specs and the task registry/queue file (for example, `docs/tasks/` or `.memory/tasks/` and the file naming convention).
   - *Issue-tracking system:* tracker in use (`Jira`, `YouTrack`, `Linear`, `GitHub Issues`, `GitLab Issues`, etc.), project/board key, and access tool (connected MCP server or CLI such as `gh issue`, `glab issue`, `jira` MCP).
2. **Numbering and linking rules:** task ID format, VCS branch naming format, and how dependencies between tasks are recorded.
3. **Procedure for committing specs, filling in the "Completion Record" by the developer, and closing tasks:**
   - how a finished technical spec is recorded (committed to a branch / published in the issue tracker) and how task closure is marked in the registry or tracker;
   - **mandatory rule in developer instructions (role prompt / `AGENTS.md` / `CLAUDE.md`):** require the developer **after task implementation and acceptance to fill in the "Completion Record" block prepared at the end of the technical spec** (acceptance date, working branch and final commit / PR, test and quality check results, mechanical expansions of the file manifest, review/testing findings and their outcomes — or an equivalent closing report on the tracker card), after which a closed task's technical spec becomes an immutable archival record.
