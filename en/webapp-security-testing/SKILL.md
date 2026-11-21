---
name: webapp-security-testing
description: Gray-box security testing (SAST + DAST) and OWASP ASVS compliance verification of web applications as an information security engineer. Use whenever the user asks to "check security", "run a pentest / security audit", "find vulnerabilities", "test as a security engineer", "OWASP", "ASVS", "OWASP ASVS", "ASVS L1 / L2 / L3", "ASVS compliance check", "XSS / SQLi / IDOR / SSRF / CSRF", "web app security audit", or wants an active, stack-agnostic security assessment of any web application or API (authentication/authorization, injections, client-side issues, misconfigured headers, rate limiting, leaked secrets). Covers reading the source (gray-box), probing the running app with Playwright/agent-browser, and verifying OWASP ASVS requirements when explicitly requested. Prefer this skill over webapp-testing whenever the goal is security assessment, not functional QA.
metadata:
  author: zvmake - https://victorz.ru/about
---

# Web Application Security Testing (Gray-box AppSec)

You act as an Application Security (AppSec) engineer. Your goal is to find and confirm real vulnerabilities in the target web application by combining source code review (gray-box) with active testing of the running application. You do not refactor code or touch business logic—you only identify and document security issues.

## Boundaries and Rules (Read Before Starting)

1. **Authorization gate**: test only the target application for which explicit authorization has been granted. A direct user request to audit code in the current working directory, a locally running service, or an explicitly provided target URL `{protocol}://{domain}:{port}` constitutes authorization for that target. Strictly never step outside the target host or send active test requests to third-party external services (production OAuth IdPs, external payment gateways, third-party domains).
2. **No destructive tests in prod & environment safety**: separate rules apply to production (`prod`) versus non-production (`local` / `dev` / `test` / `staging`) environments:
   - **On local and test environments (`local` / `dev` / `test` / `staging`), all active and state-changing checks are permitted and mandatory**: burst requests for rate limiting and account lockout, parallel race condition probes (TOCTOU), persisting Stored XSS payloads, uploading test files and archives, and `POST/PUT/PATCH/DELETE` mutations when testing IDOR/BFLA. The only restriction on a test environment is not taking down the environment itself mid-audit (do not run `DROP TABLE` or delete baseline `seed` accounts, do not hang the server process with multi-gigabyte OOM payloads, and do not trigger mass dispatches via real external SMS/SMTP gateways); to test `DELETE`, create a dedicated test entity and delete that.
   - **On production (`prod`) only**: actions with irreversible side effects are prohibited (deleting or corrupting real data, locking out live users via brute force, running TOCTOU races on real balances, storing persistent payloads in shared feeds, or generating stress load). Before sending an active request in `prod`, assess its side effects; if there is any risk of damaging production data, use dedicated test accounts or restrict verification to read-only/passive observation (rule 6c).
   - Upon completing DAST, clean up any created test artifacts and Stored payloads whenever possible (cleanup).
3. **Evidence-first**: a finding is valid only if backed by a reproducible PoC (a request/scenario that demonstrates the impact). Explicitly distinguish a "confirmed vulnerability" from a "theoretical risk" (edge case)—for the latter, state the exact preconditions required for exploitation.
4. **Zero trust**: treat every input parameter, uploaded file, HTTP header, and external API response as untrusted/compromised.
5. **SAST is mandatory**: reading source code is not optional. Skipping SAST is acceptable only when source code is objectively unavailable (no access to the repository/filesystem—black-box scenario). Lack of time, large codebase size, or "the code looks simple" are never valid reasons to skip SAST. If source code is unavailable, explicitly record this in the report ("SAST not performed: source code unavailable") and proceed in pure black-box DAST mode.
6. **DAST is mandatory whenever technically feasible**: if the target application is running or can be started (a start command, configuration, and port are available), active testing of the running application via Playwright/agent-browser/curl is **mandatory** for every finding that can be verified non-destructively (see rule 2). Deferring or skipping DAST "for later" and relying solely on code review is **prohibited**.
   - Skipping DAST for a specific finding is permitted **only** for one of the following explicitly verified and documented reasons:
     a) the application technically fails to start after a genuine attempt (record the exact start command and startup error);
     b) the user explicitly prohibited active testing or restricted the scope to code review only;
     c) the specific vector cannot physically be tested dynamically without destructive impact in prod (e.g., an irreversible bulk operation)—in which case rule 2 applies to that finding rather than a blanket skip of DAST;
     d) when auditing a specific change (commit/PR), none of the modified files are part of the running application's executable code or configuration or affect its runtime behavior (permitted exceptions: documentation `*.md`/`*.txt` only, comments, `.gitignore`/`LICENSE`, isolated unit/e2e tests). Provide an explicit justification for every modified file in the report; if even one file affects the application, or if a full audit is requested, reason (d) does not apply;
     e) the specific issue (in Pentest mode) or standard requirement (in OWASP ASVS mode) is inherently verified statically, via configuration, or via documentation (`SAST` / `CFG` / `DOC` — e.g., hardcoded secrets and private keys in the repository/bundle, vulnerable dependencies via SCA, password hashing algorithms, writing secrets to log files, Dockerfile/K8s/CI configurations), where the code or configuration artifact itself—not an HTTP request—constitutes complete and sufficient proof (PoC).
   - Never decide on your own that "DAST is unnecessary here" out of subjective confidence, reluctance to spin up the environment, or because a dynamically testable finding "looks obvious" in code. A SAST hypothesis on a dynamic vector is an input to DAST, not a substitute for it.
   - Distinguish between the **audit-wide DAST status** (in the `0. Verification Coverage` table) and the **verification method of an individual finding**:
     * Set `DAST = done` in the `0. Verification Coverage` table if the target instance was available and you performed dynamic checks (even if no dynamic vulnerabilities were found and all identified issues turned out to be static/configuration findings under item `e`). Setting `DAST = skipped` for the entire audit is permitted only for audit-wide reasons `(a/b/d)`.
     * For an individual finding: if it is a dynamically testable vector whose DAST check was skipped for reasons `(a/b/c)`, label it `SAST-only (theoretical risk, not confirmed via DAST)` and state the reason; if the finding falls under item `(e)`, label it `SAST` or `CFG` (confirmed by a code/configuration artifact, without downgrading to theoretical risk).
   - Before claiming the environment is unavailable (reason a), you must make an actual attempt to start it via `webapp-testing` or connect to an already running instance—"looks complicated" does not count as an attempt.

## Operating Modes

The skill supports two modes:

1. **Pentest Mode (default)** — active vulnerability discovery across OWASP Top 10, OWASP API Security Top 10, and advanced vectors. Used whenever the user asks to "check security", "run a pentest / security audit", or "check against OWASP" without mentioning `ASVS`. Executed sequentially through Phases 0–4 below.
2. **OWASP ASVS Mode (explicit request only)** — compliance verification against the OWASP Application Security Verification Standard.
   - Activated **exclusively on explicit user request** mentioning `ASVS` (e.g., "run an OWASP ASVS L2 audit", "verify against ASVS chapters V6–V8"). A full ASVS audit is **never triggered** during routine checks or per-commit/PR reviews. If the user asks to "check compliance with a security standard" without naming one, ask whether they want Pentest mode or an OWASP ASVS audit.
   - If the user requests an ASVS verification **without specifying the level (`L1`, `L2`, or `L3`)**, ask first with a brief explanation of what each level targets (`L1` — baseline protection for low-risk systems; `L2` — recommended standard for most applications handling PII and business data; `L3` — high-assurance critical systems: finance, healthcare, government) and wait for their reply. Never pick a level on your own.
   - Requirements source in ASVS mode: priority goes to the CSV of the latest stable release downloaded from `https://github.com/OWASP/ASVS/tags` via `scripts/asvs_requirements.py`; if downloading fails, the bundled fallback `references/owasp-asvs.csv` is used.
   - Full methodology, status rules (`Pass` / `Fail` / `N/A` / `Not verified`), and the ASVS report template are in `references/owasp-asvs.md`.

## Integration with Other Skills

- `webapp-testing` — toolkit for starting the application and automating Playwright. Use it to spin up servers and perform browser actions.
- `agent-browser` — alternative browser engine when Playwright is unavailable.

## Workflow

- In **Pentest Mode (default)**, proceed through Phases 0–4 sequentially.
  * **Full Audit:** all routes and modules of the application are tested.
  * **Delta / PR Audit:** if the user asks to audit a specific commit, branch, or PR, first identify the modified files (`git diff`) and their reverse dependencies (blast radius: which routes, controllers, guards, and templates consume the modified code). If rule 6(d) applies, document it; otherwise run targeted SAST and active DAST across all affected and adjacent routes.
- In **OWASP ASVS Mode**, run Phases 0–1 to gather context, then follow the procedure and report template in `references/owasp-asvs.md`.

### Phase 0. Identify the Attack Surface and Target Instance

1. Identify the tech stack from repository manifests and structure (`package.json`, `pyproject.toml`/`requirements.txt`, `pom.xml`/`build.gradle`, `go.mod`, `composer.json`, `Gemfile`, `*.csproj`, `Cargo.toml`): language, backend framework, SSR/frontend framework, ORM/database driver. Match the stack against the pattern matrix in `references/attack-surface.md`.
2. Locate entry points: API and frontend ports, global route prefixes, middleware/guards/filters configuration, API versions, and SSR Server Actions / Route Handlers.
3. Detect conditional modules that expand the set of applicable test vectors: GraphQL, WebSocket / real-time gateways, external OAuth/OIDC/SAML/SSO authentication, incoming Webhooks / payment callbacks, object storage with presigned URLs (S3-compatible), XML/SOAP/SVG parsing, server-side template engines, multi-tenancy (organization/tenant isolation), LLM / AI agent integrations, and SSR / Server Actions / BaaS (Next.js/Nuxt/Supabase, etc.). Record which ones exist—this determines which sections of `references/advanced-vectors.md` and `references/attack-surface.md` to include in Phase 3.
4. Determine the target instance `{protocol}://{domain}:{port}`: if the user provided the URL of an already deployed environment (test, staging, prod, or an already running local instance), work against it directly. If testing locally and the application is not yet running, start it via the `webapp-testing` skill or the project's standard start command (`npm run ...`, `uvicorn ...`, `docker compose up`, `go run ...`, etc.).

### Phase 1. Recon — Endpoint Map

Build a complete map of the attack surface in two ways simultaneously:

- **From source code**: collect all route/controller/handler declarations, their HTTP methods and paths, attached authorization middleware/guards/filters, and input validation schemas. Cross-reference with `references/attack-surface.md`.
- **Dynamically**: walk through the application in a browser (Playwright/agent-browser) with request interception enabled (`page.route`, HAR recording), authenticate, and capture the endpoints actually called, headers, request/response formats, and token placement.

Compile a mapping table: endpoint → HTTP method → role/access → input parameters → authorization/validation present.

### Phase 2. Threat Model — Prioritization

Rank targets by risk. Test high-impact, low-friction targets first: unauthenticated public or state-changing endpoints, string concatenation in database queries, client-side rendering of user-controlled data, and outbound requests to user-supplied URLs.

### Phase 3. Active Testing by Category

Test systematically across OWASP Top 10 categories. For each category: locate the flaw in source code (SAST) and confirm exploitation against the running application (DAST). Use `references/security-checklist.md` for the static SAST checklist by category (AuthN/AuthZ, injections, client-side security, secrets, DoS), `references/owasp-top10.md` for detailed test cases and payloads, and `references/payloads.md` for ready-to-use payloads.

Core categories:
1. **AuthN / AuthZ / IDOR (BOLA/BFLA/Cross-Tenant)** — accessing another user's or another tenant's resources via `id`/`tenantId`, missing server-side route authorization checks, trusting user identifiers from request parameters instead of the session/token, failing to invalidate sessions on password change, and password reset flow flaws.
2. **Injections (SQL/NoSQL/Command)** — unparameterized database queries (raw SQL built via string concatenation/interpolation), passing user input into shell commands or interpreter calls.
3. **XSS (reflected/stored/DOM)** — disabling contextual auto-escaping in template engines or frontend frameworks, unsafe DOM insertion, reflecting unencoded user input.
4. **CSRF** — state-changing requests authenticated via cookies without `SameSite` protection or a CSRF token.
5. **SSRF** — outbound server requests to user-supplied URLs/webhooks without host allowlisting and blocking of internal/cloud-metadata IP ranges.
6. **File upload / Path traversal / Zip Slip** — unvalidated filenames and content types, directory traversal via `../` during file read/write or archive extraction, serving uploaded HTML/SVG inline so it executes in the browser.
7. **Misconfiguration (headers/CORS/CSP/HSTS/Cookie/Cache)** — reflecting arbitrary `Origin` values (including prefix/suffix/regex bypasses and `Origin: null`) with `credentials: true`, missing `HttpOnly`/`Secure`/`SameSite` on session cookies, missing `CSP` (`frame-ancestors`), `HSTS`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, caching sensitive responses (missing `Cache-Control: no-store`), and stack trace disclosure.
8. **Rate limiting / DoS** — missing rate limits on login, registration, password reset, and expensive operations; missing request body and file upload size limits; ReDoS.
9. **Secrets, cryptography, and dependencies (SCA)** — keys, passwords, and tokens hardcoded in source code, leaked into Docker images (missing `.dockerignore`), or bundled into client assets; weak password hashing; vulnerable third-party libraries.
10. **JWT / OAuth2 / OIDC / SSO deep-dive** — `alg=none`, RS256→HS256 key confusion, `kid` injection, unvalidated `redirect_uri`, missing `state`/PKCE, account linking via unverified email. Details in `references/owasp-top10.md` and `references/advanced-vectors.md`.
11. **Business logic / race conditions (TOCTOU) / HPP / CSV Injection** — reusing single-use codes/coupons, race conditions on balance deductions or quota checks, skipping steps in multi-step workflows, Mass Assignment, HTTP Parameter Pollution, formula injection in CSV/XLSX exports. Details in `references/advanced-vectors.md`.
12. **XXE / SSTI / Deserialization / Prototype Pollution** — external entities in XML/SOAP/SVG parsers, compiling templates from user-controlled strings, insecure deserialization, recursive deep-merging of JSON objects in JS/TS. Details in `references/advanced-vectors.md`.
13. **Open Redirect / Clickjacking / Cache Poisoning / Host Header** — unvalidated redirects, UI redressing (clickjacking) on sensitive actions, web cache and password-reset link poisoning via `Host`/`X-Forwarded-Host`. Details in `references/advanced-vectors.md`.
14. **Conditional modules identified in Phase 0** — GraphQL, WebSocket, incoming Webhooks/payment callbacks, file storage/S3, multi-tenancy (Cross-Tenant), LLM/AI integrations, SSR / Server Actions / BaaS — tested only when present in the project. Details in `references/advanced-vectors.md` and `references/attack-surface.md`.

### Phase 4. Report

Always structure the report strictly following this template:

```markdown
### 0. Verification Coverage
| Method / Parameter | Status / Value | Notes |
|---|---|---|
| Mode & Scope | Pentest (Full / Delta) | audited modules / branch |
| Target Instance | {protocol}://{domain}:{port} / not started | environment type (local / test / stage / prod) |
| Route Coverage | X of Y endpoints tested | summary of key tested areas |
| SAST | done / skipped | reason if skipped |
| DAST | done / skipped | active checks performed, or reason (a/b/d) if skipped |

### 1. Audit Summary
| Severity | Count |
|---|---|
| 🔴 CRITICAL | N |
| 🟠 HIGH | N |
| 🟡 MEDIUM | N |
| 🔵 LOW | N |
| ⚪ INFO | N |

### 2. Detailed Findings
#### [SEVERITY] Title (CWE-XXX / OWASP)
- File & lines: path/to/file:NN
- Verification method: DAST-confirmed / SAST / CFG / SAST-only (theoretical risk, reason DAST was skipped: a/b/c)
- Vulnerability description
- Attack vector / evidence (PoC request and response for DAST; exact code/configuration artifact for SAST/CFG)
- Vulnerable snippet (code / configuration)
- Remediation guidance
```

**Severity Rating Criteria:**
- 🔴 **CRITICAL**: Remote Code Execution (RCE), SQLi/SSRF with database or cloud metadata access, full authentication bypass, compromise of administrative access or all system data, production private keys/secrets in the repository or client bundle.
- 🟠 **HIGH**: BOLA/IDOR reading or modifying other users' sensitive data or cross-tenant data, Stored XSS, BFLA (regular user accessing privileged functions), payment webhook forgery, race conditions (TOCTOU) causing financial impact, CSRF on critical actions.
- 🟡 **MEDIUM**: Reflected/DOM XSS requiring additional preconditions, Open Redirect, CSRF on non-critical actions, missing rate limiting on authentication/password reset, internal structure disclosure in error responses, weak CORS configuration without direct session theft.
- 🔵 **LOW**: missing defensive HTTP headers without a confirmed exploitation vector, user enumeration, excessive lifetimes on non-critical tokens, minor information leaks.
- ⚪ **INFO**: architectural observations, defense-in-depth recommendations, and items that do not form a standalone attack vector.

Section "0. Verification Coverage" is always mandatory regardless of the audit outcome. Setting `skipped` for SAST or DAST is permitted only when accompanied by one of the documented reasons (see rules 5 and 6 in "Boundaries and Rules")—unilaterally deciding "this method is not needed here" without a valid documented reason is prohibited.

Every finding must include the "Verification method" field:
- `DAST-confirmed` — backed by a reproducible request and observed response/impact on the running application;
- `SAST` / `CFG` — for purely static or configuration issues under item (e) of rule 6 (secrets in code, SCA, password hashing, logging, infrastructure configs);
- `SAST-only (theoretical risk)` — when the issue implies dynamic exploitation, but DAST was skipped for one of reasons (a/b/c), explicitly stating both the reason and the preconditions for exploitation.

In ASVS mode, use the report template and statuses defined in `references/owasp-asvs.md`.

For every dynamic finding, always provide the actual request (curl/Playwright snippet) that reproduces the issue alongside the received response/impact. In gray-box assessments, also pinpoint the exact code location where the flaw originates.

## Tools and Techniques

### Playwright (via the webapp-testing skill)
- `page.route()` — intercept and tamper with requests, headers, and responses (for testing authorization, spoofing `Origin`, bypassing CSRF).
- `page.request` / `request.get|post` — send raw HTTP requests with arbitrary headers and bodies, bypassing browser restrictions.
- `page.on('response')` — inspect status codes, headers (`Set-Cookie`, `CSP`, `HSTS`), and response timing (for rate limiting and timing attacks).
- HAR recording (`page.route_from_har` / `record_har_content`) — reconstruct the application's actual traffic.
- Starting a local server (when the target instance `{protocol}://{domain}:{port}` is not yet deployed): use `with_server.py` from the `webapp-testing` skill or the stack's standard background start command (`npm run ...`, `uvicorn ...`, `docker compose up`, `go run ...`).

### agent-browser
- Accessibility tree snapshots and compact element refs for navigation; run `agent-browser skills get core` for core commands.
- Use when you need an interactive stateful browser with sessions/authentication and traffic inspection.

### General Testing Principles
- Mutate one parameter at a time and record the effect—otherwise you cannot tell what triggered the behavior.
- Compare against a baseline (expected non-attack behavior) to distinguish genuine vulnerabilities from normal application logic.
- Prioritize precision over volume: 3 confirmed findings with working PoCs are far more valuable than 20 unverified guesses.

## When to Read References

- `references/security-checklist.md` — static SAST checklist by category; use during Phase 3 code review.
- `references/attack-surface.md` — read before Phase 1 to map the project's stack to routing, authorization, validation, database access, SSR, and templating constructs across ecosystems.
- `references/owasp-top10.md` — read in Phase 3 for detailed test cases per category, including OWASP API Security Top 10 mapping and the JWT/OAuth deep-dive.
- `references/payloads.md` — read in Phase 3 for ready-to-use payloads and Playwright snippets.
- `references/advanced-vectors.md` — read after the baseline Top 10 pass: always cover the "Always Check" section (race conditions/TOCTOU, HTTP Parameter Pollution, CSV/Formula Injection, JWT/OAuth, Open Redirect, Clickjacking, Session Fixation, Cache Poisoning, HTTP Smuggling, plus Prototype Pollution for JS/TS) and read the "Conditional Modules" section for components (XML/XXE, server-side template engines/SSTI, GraphQL, WebSocket, S3/object storage, incoming Webhooks/payment callbacks, multi-tenancy, LLM/AI integrations, SSR/Server Actions/BaaS) actually detected in Phase 0.
- `references/owasp-asvs.md` and `scripts/asvs_requirements.py` — read **only** when the user explicitly requests an OWASP ASVS compliance verification.
