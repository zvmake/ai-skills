# Large-Scale Cross-Cutting Property Audit Report Template

Ready-to-use structure for a cross-cutting audit report (`SKILL.md`, Section 5 — "Large-Scale Cross-Cutting Property Audit"). Keep the final report to 1–2 pages, with no code dumps and no documentation summaries.

```markdown
# Cross-Cutting Audit Report: <audited property / invariant>

## 1. Scope Justification and Coverage Matrix

| Domain / Module (Risk Surface) | Item 1: <invariant> | Item 2: <concurrency> | Item 3: <failures / retries> | Auditor |
|---|---|---|---|---|
| `<module A>` | Finding #1 | Verified, no issues | Finding #2 | Domain 1 (+ S1 verifier) |
| `<module B>` | Verified, no issues | Verified, no issues | Verified, no issues | Domain 2 |
| `<module C>` | Out of property scope (<reason>) | Out of property scope (<reason>) | Out of property scope (<reason>) | — |

## 2. Top Most Dangerous Risks (S1 / S2)
1. **[#1 | S1 Critical]** `<file:line>` — <concise summary and manifestation scenario>.

## 3. Unified Registry of Verified Findings

| # | Severity | Location (`file:line`) | Invariant Violation Scenario | Resolution Type and Action |
|---|---|---|---|---|
| 1 | `S1 Critical` | `<path/file:NN-MM>` | <step-by-step failure/drift mechanism> | `remediation task` / `cross-cutting rule` / `product decision fork (question for stakeholder)` / `accepted limitation` |

## 4. Product Decision Forks for the Stakeholder (if any; otherwise — "None")
1. **<Core question in plain language>:**
   - **Option 1 (Recommended):** <description, pros/cons>.
   - **Option 2:** <description, pros/cons>.
```
