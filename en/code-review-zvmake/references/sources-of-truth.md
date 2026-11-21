# Sources of Truth for Code Review (Universal Search Order)

Reference guide for Step 2 of `SKILL.md`. The skill does not assume any fixed documentation layout: sources of requirements and standards are discovered in the repository and in the prompt context. Below is where to look, how to resolve conflicts, and what to do when sources are absent.

Perform searches using the agent's built-in tools (`glob` / `grep` / `read` or equivalents) while excluding dependency, build, and VCS directories. Read only files relevant to the affected modules and project-wide rules; do not load the entire repository documentation into context.

---

## 1. Project Process Guidelines (Read First)

Instructions for AI agents and developers may override review behavior: where technical specs and module contracts live, which directories are internal/auxiliary and excluded from scope, what report format is mandatory, and how findings must be tagged. Locate and read them before gathering other sources.

- AI agent instructions: `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, or equivalents depending on your project — at the repository root and in directories of affected modules (nested files refine root-level ones).
- Contribution and review guidelines: `CONTRIBUTING*`, `CODE_REVIEW*`, `REVIEWING*`, `.github/pull_request_template.md`, `CODEOWNERS`, or equivalents.
- Project and agent knowledge bases (if present): directories such as `.memory/`, `memory-bank/`, `.ai/`, `.docs/`, `docs/`, or equivalents — determine file structure and purpose from their index/README rather than guesswork.

If project guidelines specify the locations of technical specs, module contracts, cross-cutting patterns, DB schemas, or the reporting format, follow those directly and use the sections below as a supplement.

## 2. Sources for Axis `Spec & Contracts`

| Source | Where to Look |
|---|---|
| Current prompt requirements | message from the user or calling agent, attached files, and links |
| Task / issue / PR / MR description | text in the prompt; if a tracker CLI is available — read-only commands only (for example, `gh pr view`, `gh issue view`, `glab mr view`) |
| Task files and specifications | task/specification directories specified in project guidelines; `docs/**`, `spec*/**`, `requirements*` |
| Architectural decisions | `docs/adr/**`, `adr/**`, `docs/decisions/**`, `ARCHITECTURE*` |
| API and message contracts | `openapi.*`, `swagger.*`, `*.graphql` / `schema.graphql`, `*.proto`, `*.schema.json`, `asyncapi.*`, `*.avsc` |
| Data schema | migrations (`migrations/`, `db/migrate/`, `alembic/`, Flyway / Liquibase resources), ORM schemas (for example, `schema.prisma`, models/entities), DB schema documents |
| Public types / DTOs | shared contract packages, `contracts/`, `shared/`, `types/`, `dto/` directories and equivalents identified from imports in modified code |
| Stated intent of changes | PR/MR title and description, commit messages (`git log <base>..HEAD`) |

## 3. Sources for Axis `Architecture, Reliability & Standards`

| Source | Where to Look |
|---|---|
| Coding and architecture standards | `CODING_STANDARDS*`, `STYLEGUIDE*`, `*GUIDELINES*`, `CONVENTIONS*`, `ARCHITECTURE*`, `docs/**` sections referenced by instructions in Section 1 |
| Cross-cutting patterns and project canons | pattern/canon directories specified in project guidelines |
| Linter, formatter, and typechecker configs | `eslint.config.*`, `.eslintrc*`, `biome.json*`, `.prettierrc*`, `tsconfig*.json`; `pyproject.toml` (`[tool.ruff]`, `[tool.mypy]`, `[tool.black]`), `setup.cfg`, `.flake8`, `mypy.ini`; `checkstyle*.xml`, `detekt*.yml`; `.editorconfig`, `Directory.Build.props`, `.globalconfig`; `.golangci.y*ml`; `rustfmt.toml`, `clippy.toml`; `phpstan.neon*`, `psalm.xml`, `phpcs.xml*`; `.rubocop.yml` |
| Module boundary rules | `.dependency-cruiser.*`, `eslint-plugin-boundaries` / `@nx/enforce-module-boundaries` rules, ArchUnit tests, `.importlinter`, NetArchTest tests, `.go-arch-lint.yml`, `deptrac.yaml`, `packwerk.yml` |
| Quality thresholds and gates | CI configuration (`.github/workflows/**`, `.gitlab-ci.yml`, and equivalents), coverage thresholds in test runner configs |

Rules enabled in a linter/formatter/typechecker that actually run in CI are not duplicated manually (Rule 4 of `SKILL.md`). Rules disabled in their configuration are not reported as project standard violations, though the underlying issue may still be raised on substance (for example, a disabled check hiding a real defect).

## 4. Source Priority in Case of Conflict

1. Explicit user instructions in the current prompt (review scope, comparison base, review focus).
2. Task requirements and agreed contracts (technical spec, specification, API contracts, DB schema).
3. Documented project guidelines, standards, and patterns.
4. Language/framework idioms and generally accepted practices (`SKILL.md` checklist, `references/stack-matrix.md`).

If sources at the same priority level contradict each other or a requirement leads to a defect (data race, data loss, security flaw), report it as a finding with source `requirements/standard defect` rather than silently picking one interpretation.

## 5. Missing Sources

| Situation | Action | Note in Report |
|---|---|---|
| Requirements neither provided nor found | Axis 1 is verified against stated intent (PR/MR, commits) and internal consistency of changes | "requirements not provided (verified against stated intent)" |
| Neither requirements nor stated intent exist | ask the user about the goal of the changes; if unanswered — Axis 1 is limited to backward compatibility and seam integrity | same + list of unverified aspects |
| Project standards not found | Axis 2 is verified against the `SKILL.md` checklist and stack idioms | "standards not found (generally accepted practices)" |
| Document is referenced, but file is inaccessible | do not reconstruct contents by guesswork | `PENDING` verdict or finding listing the missing information |
