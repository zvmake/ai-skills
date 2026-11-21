# Sources of Truth for Technical Spec Design and Audits (Universal Discovery Order)

Reference guide for Step 1 of the task design workflow and preparing a large-scale audit (`SKILL.md`). The skill assumes no fixed folder layout in a project: sources of requirements, data schemas, contracts, and standards are discovered inside the repository itself and from the request context.

Run discovery using your AI harness's built-in file search and read tools (reading targeted line ranges rather than loading large files in full, or using safe read-only commands like `git grep` / `rg` when dedicated file tools are unavailable), excluding dependency, build-artifact, and VCS directories (`node_modules`, `vendor`, `.venv`, `target`, `build`, `dist`, `bin`, `obj`, `.git`). Read only targeted files in batches — never load the repository's entire documentation tree at once.

---

## 1. Repository Instructions and Process Guidelines (Read First)

Check for root-level and module-level project instructions — they define local conventions: **where tasks and technical specs are stored and recorded** (in repository directories or in an external issue-tracking system — `Jira`, `YouTrack`, `Linear`, `GitHub/GitLab Issues`, etc.), how task IDs and branch names are formatted, which directories are administrative and excluded from the code file manifest, and what formatting constraints apply:

- Agent and contributor instructions: `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `CONTRIBUTING*`, `.cursorrules`, `.cursor/rules/**`, `.windsurfrules`, `.clinerules`, `.github/copilot-instructions.md`, and equivalents.
- Project knowledge bases and architectural memory (when present): directories such as `docs/`, `adr/`, `wiki/`, `.docs/`, `.memory/`, `memory-bank/`, and equivalents — read their table of contents (`README*` / index) first to cherry-pick relevant files and avoid flooding context with archives.

Whenever repository-specific rules define where tasks/technical specs live (filesystem directory or issue tracker), how statuses are recorded, line-length limits, or links to local conventions, follow the project's rules strictly on top of the baseline requirements in `SKILL.md`.

---

## 2. Where to Find Inputs for Technical Spec Sections

| Input Category | Typical Locations in the Repository and Request |
|---|---|
| **Task registry, dependencies, and related technical specs** | storage location defined by project rules: a tasks directory in the repository filesystem or an external issue-tracking system (`Jira`, `YouTrack`, `Linear`, `GitHub/GitLab Issues`, etc. via built-in MCP/CLI tools) |
| **Business requirements and scenarios** | user prompt, task/issue/epic description, `docs/specs/**`, `specs/**`, `requirements*`, user stories |
| **Mockups and design system (for UI)** | attached mockups/screenshots, Figma links, prototype directories (`prototype/`, `.prototype/`, `mockups/`, `storybook/`), UI-kit / design-token packages |
| **Cross-cutting architecture and module boundaries** | `ARCHITECTURE*`, `docs/architecture/**`, `docs/adr/**`, monorepo and boundary-rule configs (`nx.json`, `turbo.json`, `pnpm-workspace.yaml`, `Cargo.toml` `[workspace]`, `go.work`, `settings.gradle*`, `*.sln`, `.dependency-cruiser.*`, `.importlinter`, ArchUnit / NetArchTest / `deptrac.yaml`) |
| **Module-specific and API contracts** | module documentation, `openapi.*` / `swagger.*`, `*.proto`, `*.graphql`, `asyncapi.*`, `*.schema.json`, public `contracts/` / `shared/` / `api/` / `dto/` packages |
| **Data model and DB schema** | ORM schemas and migrations (`schema.prisma`, `migrations/`, `alembic/`, `db/migrate/`, `src/main/resources/db/migration/` Flyway/Liquibase, EF Core `Migrations/`, SQLAlchemy / Django / TypeORM / Drizzle / GORM / Hibernate / ActiveRecord models), `DATABASE*` / ERD docs |
| **Error code registry** | centralized error enums/catalogs (`errors.*`, `error-codes.*`, `exceptions.*`, `problem-details.*`, API contract error sections) |
| **Technology stack, limits, and verification commands** | package manifests (`package.json`, `pyproject.toml`, `pom.xml`, `build.gradle*`, `*.csproj`, `go.mod`, `Cargo.toml`, `composer.json`, `Gemfile`), `Makefile` / `justfile` / `Taskfile.yml`, CI configs (`.github/workflows/**`, `.gitlab-ci.yml`), linter and test-runner configs |
| **Lessons from past failures and known limitations** | incident registries / postmortems (`incidents*`, `postmortems/`, `known-issues*`, limitation sections in ADRs and architecture docs) |

---

## 3. Source Priority and Verification Against Actual Code

1. **Actual repository code and executable schemas are the single source of truth for current system state (`As-Is`).**
   - If `docs/architecture.md`, an older technical spec, or a verbal claim in the prompt states that method `QuotaService.release_bytes` or column `archived_at` already exists, while searching code and migrations proves it is absent, the technical spec records **the actual state of the code**, explicitly notes the discrepancy, and closes it via the designed changes (or surfaces it as a blocker/question if it alters work scope).
2. **Agreed stakeholder requirements and the product specification are the source of truth for target behavior (`To-Be`).**
   - If a contradiction is found across the specification, mockups, and prompt that affects user-facing behavior, an external contract, or work scope, that is a **product decision fork**: neither pick an option silently nor defer the question — ask the stakeholder immediately (listing options with your recommendation first), obtain an answer, and resolve the fork before issuing the technical spec.
   - Resolve purely technical discrepancies (internal data structures, cross-layer signature alignment, race-condition protection) yourself in accordance with the project's architecture and record them in "Contracts", "Algorithm", and "Resolved and Open Questions".

---

## 4. Working in Repositories with Incomplete or Missing Documentation

The skill remains fully operational in projects lacking architecture docs, ADRs, formalized cross-cutting rules, or a centralized error registry:

| What Is Missing in the Repository | How to Proceed During Technical Spec Design |
|---|---|
| No rule stating where to store and record tasks and technical specs | Do not invent arbitrary directories or files — immediately ask the stakeholder where tasks and technical specs should be written (exact repository path, issue-tracker project, or chat output) |
| No architecture documentation or module descriptions | Reconstruct layer boundaries, import conventions, and registration points from actual directory structure, manifests, and imports in neighboring modules; cite verified reference code and config files in "Canonical Sources" |
| No formalized cross-cutting rules / ADRs | Never fabricate links to nonexistent documents — write out all applicable transaction, security, and idempotency invariants explicitly inside Sections 6–10 and 12 of the technical spec itself |
| No unified error code registry | Inspect existing handlers/controllers to determine the project's actual error format (`HTTPException`, RFC 9457 `ProblemDetails`, gRPC status, domain codes) and lock down the exact format in Section 8 "Error Contract" |
| No design system or mockups for a UI task | Build on existing UI components/styles in the repository; if screen elements or behavior remain ambiguous from the prompt, clarify them with the stakeholder immediately before issuing the technical spec |
| No configured migration tool or test runner | Never assume they exist by default: explicitly specify how schema changes are delivered in the technical spec or add runner/tool setup to task dependencies (or clarify the infrastructure choice with the stakeholder immediately) |
