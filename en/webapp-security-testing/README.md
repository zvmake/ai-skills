# webapp-security-testing

A universal cross-platform (Linux, macOS, Windows) skill for security testing of web applications and APIs across any stack (Node.js/TS, Python, Java/Kotlin, .NET, Go, PHP, Ruby, etc.). The agent combines static source code analysis (SAST) with dynamic testing of the running service (DAST), ensuring every reported vulnerability is backed by a reproducible proof of concept or an exact code/configuration artifact.

The skill operates in two modes:
1. **Pentest (default)** — active vulnerability hunting across OWASP Top 10, OWASP API Security Top 10, and advanced attack vectors.
2. **OWASP ASVS Compliance Audit (on explicit request)** — systematic verification of the application against the OWASP Application Security Verification Standard (levels L1, L2, L3).

## Use Cases

* Comprehensive security audits, penetration testing, and OWASP Top 10 assessments: XSS, SQL/NoSQL/Command injections, IDOR/BOLA, SSRF, CSRF, authentication flaws, and business logic vulnerabilities.
* Targeted reviews: auditing endpoint roles and access controls, scanning source code and client bundles for leaked secrets, and reviewing CORS, CSP, HSTS, JWT, and OAuth/OIDC configurations.
* **OWASP ASVS** compliance verification before major releases, after significant architectural changes, or to meet customer/regulatory requirements.

## Getting Started

1. **Provide context:** specify the path to the source code, the URL of the running service, and the testing scope (allowed roles and endpoints).
2. **Confirm authorization:** testing is performed only on systems you own or have explicit permission to test.
3. **Start the application:** if it is not already running, the agent will start it automatically via `webapp-testing`. If startup fails, the agent will record the error and proceed with static code analysis.

From there, the agent handles the rest: it detects the tech stack from project manifests, parses routes and configurations, builds an endpoint map, prioritizes risks, and probes vulnerable areas with real requests within the defined scope.

## How It Works (Default Pentest Mode)

1. **Environment discovery:** the agent identifies the tech stack, ports, global settings, and conditional modules (GraphQL, WebSocket, OAuth/OIDC/SSO, incoming Webhooks/payment callbacks, S3/object storage, XML/template engines, multi-tenancy, LLM/AI).
2. **Endpoint mapping:** built simultaneously from source code and live browser traffic, capturing HTTP methods, roles, parameters, and authorization/validation controls.
3. **Risk prioritization:** public and state-changing endpoints, database query construction points, user content rendering, and outbound network calls are tested first.
4. **Vulnerability testing:** covers OWASP categories and specialized vectors (JWT/OAuth, race conditions, XXE, SSTI, prototype pollution, open redirect) using a dual approach: identifying the flaw in code and confirming exploitation against the live instance.
5. **Report generation.**

---

## OWASP ASVS Compliance Verification

### What OWASP ASVS Is and How It Differs from OWASP Top 10

* **OWASP Top 10** is a list of the 10 most common risk categories. It answers the penetration tester's question: *"Which vulnerabilities in the application can be exploited?"*
* **OWASP ASVS (Application Security Verification Standard)** is a comprehensive catalog of security control requirements across architecture, code, and configuration (spanning validation, authentication, and session management to cryptography, TLS, logging, and data protection). It answers the question: *"Are all required security controls implemented, and does the application meet its target security level?"*

### ASVS Levels

Levels are cumulative: L2 includes all L1 requirements, and L3 includes both L1 and L2:

| Level | Intended Systems |
|---|---|
| **L1** | Baseline security hygiene: low-risk applications, internal utilities, or a first step toward compliance. |
| **L2** *(recommended)* | Standard target for most web applications and APIs handling personally identifiable information (PII), payments, or sensitive business logic. |
| **L3** | High-assurance critical systems: fintech and banking, healthcare, government, and critical infrastructure. |

Requirements covering documentation, external infrastructure, and organizational controls appear across all levels (starting at L1, with the highest proportion at L3)—if those artifacts are absent from the repository, the agent lists them as follow-up questions for the system owner (`Not verified`).

### When to Run ASVS

A full ASVS audit **should not** be run on every commit or minor change—it is broad and resource-intensive. Therefore, the skill enforces a strict rule: **ASVS mode is activated only on explicit user request**. In all other cases, the fast, targeted Pentest mode runs by default.

Run an ASVS verification:
* before launching a new system or major release to production;
* after significant architectural changes (switching authentication schemes, adopting SSO/OAuth, redesigning RBAC);
* periodically (e.g., quarterly or semi-annually) and when preparing for an external audit.

### How to Run an ASVS Verification

Include `ASVS` in your prompt. If you do not specify a level (`L1`, `L2`, or `L3`), the agent will ask which level to target and briefly explain the differences.

Example prompts:
* `Run a full OWASP ASVS L2 audit`
* `Verify the application against OWASP ASVS L1`
* `Run an ASVS L2 check on chapters V6, V7, and V8 only (authentication, session management, authorization)`
* `Check OWASP ASVS compliance` *(the agent will ask which level to use)*

### Keeping ASVS Requirements Up to Date and Offline Usage

The skill comes bundled with the official **OWASP ASVS** requirements file (`references/owasp-asvs.csv`), though the standard may receive updates over time.

Accordingly, the agent works as follows:
1. When starting a verification, the agent **first attempts to download the CSV of the latest stable release** from the official repository [`https://github.com/OWASP/ASVS/tags`](https://github.com/OWASP/ASVS/tags).
2. If the environment has no internet access or GitHub is unreachable, the agent **automatically falls back to the bundled file** `references/owasp-asvs.csv` and explicitly states which source was used in the report.

**If you work in an air-gapped environment without internet access and want to update the requirements CSV manually:**
1. Open the tags/releases page: [`https://github.com/OWASP/ASVS/tags`](https://github.com/OWASP/ASVS/tags) (or [`https://github.com/OWASP/ASVS/releases`](https://github.com/OWASP/ASVS/releases)).
2. **Pay attention when downloading:**
   * **Do not download the `latest` (Bleeding Edge) release** — it is an unstable draft build auto-generated from the `master` branch and is not intended for audits. Choose the latest versioned stable release tagged `vX.Y.Z_release` (or `vX.Y.Z`).
   * Under the release Assets, download the file named **`OWASP_Application_Security_Verification_Standard_<X.Y.Z>_en.csv`**.
   * **Do not pick the `.legacy.csv` file** (`..._en.legacy.csv`) — it uses a deprecated column layout kept only for backward compatibility.
3. **Rename the downloaded file to `owasp-asvs.csv`** and place it in the `references/` directory (replacing `references/owasp-asvs.csv`).

---

## Report Structure

### In Pentest Mode (Default)
* **Coverage metrics:** status of static (SAST) and dynamic (DAST) analysis, with documented reasons if either method was skipped.
* **Severity summary:** breakdown of findings across CRITICAL, HIGH, MEDIUM, LOW, and INFO.
* **Vulnerability cards:** file path and line numbers, vulnerable snippet, verification method (`DAST-confirmed`, `SAST`/`CFG` for purely static/configuration issues, or `SAST-only (theoretical risk)` with the reason DAST was skipped), reproducible PoC, and remediation guidance.

### In OWASP ASVS Mode
* **Verification parameters:** ASVS version and CSV source (downloaded latest release or local fallback file), selected level (`L1`/`L2`/`L3`), verified chapters, SAST/DAST status, and the path to the full working checklist.
* **Chapter compliance summary table:** count of requirements in `Pass`, `Fail`, `N/A`, and `Not verified` statuses, plus the overall verdict.
* **Non-compliance cards (`Fail`):** mapped to the ASVS requirement ID (`V<chapter>.<section>.<number>`), CWE, evidence (code / configuration / PoC request), and remediation guidance.
* **List of unverified items and questions for the system owner (`Not verified`)** — for example, regarding external infrastructure or organizational policies absent from the repository.

## Repository Structure

* `SKILL.md` — operating rules, boundaries, modes, and workflow.
* `references/attack-surface.md` — stack-agnostic attack surface map and reference matrix of dangerous patterns across major languages and frameworks.
* `references/security-checklist.md` — static analysis (SAST) code inspection checklist.
* `references/owasp-top10.md` — test cases for OWASP Top 10 and OWASP API Security Top 10, including JWT and OAuth/OIDC.
* `references/advanced-vectors.md` — vectors beyond Top 10: XXE, SSTI, race conditions (TOCTOU), prototype pollution, open redirect, GraphQL, WebSocket, S3, incoming Webhooks, multi-tenancy, LLM/AI.
* `references/payloads.md` — test payloads and verification snippets using Playwright and `curl`.
* `references/owasp-asvs.md` — OWASP ASVS (L1/L2/L3) compliance audit methodology, per-section verification method mapping, and report template.
* `references/owasp-asvs.csv` — official OWASP ASVS requirements dataset (used as an offline fallback when network access is unavailable).
* `scripts/asvs_requirements.py` — script for downloading the latest stable ASVS release and generating a working checklist for the selected level and chapters.

## Dependencies

Dynamic testing relies on external skills:

* [webapp-testing](https://github.com/anthropics/skills/tree/main/skills/webapp-testing) *(Anthropic)* — building, starting the application, and driving the browser via Playwright.
* [agent-browser](https://github.com/vercel-labs/agent-browser/tree/main/skills/agent-browser) *(Vercel Labs)* — alternative browser automation engine when Playwright is unavailable.

## OWASP ASVS Material License

`references/owasp-asvs.csv` is part of the [OWASP Application Security Verification Standard](https://owasp.org/www-project-application-security-verification-standard/) project, © OWASP Foundation, and is distributed under the [Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)](https://creativecommons.org/licenses/by-sa/4.0/) license.

## Limitations

* **Read-only assessment:** the agent identifies vulnerabilities without modifying the target project's codebase.
* **Data safety:** destructive actions in production are strictly prohibited. On production environments, the agent does not delete data, perform bulk mutations, or generate stress load. Dedicated test/staging environments are recommended for active testing.
* **Target availability:** without a running service, the assessment is limited to static code and configuration analysis, which is explicitly noted in the report.
* **Responsibility:** using this tool and any consequences of testing remain the sole responsibility of the user.
