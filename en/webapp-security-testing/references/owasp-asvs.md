# ASVS Mode — OWASP ASVS Compliance Verification

The OWASP Application Security Verification Standard (ASVS) is a framework of security requirements and controls for web applications and APIs. Unlike the OWASP Top 10 (a list of broad risk categories), ASVS provides testable requirements across architecture, source code, and configuration. Every requirement receives an explicit verification status backed by concrete evidence.

ASVS mode answers the question "does the application comply with the target ASVS level?". Pentest mode answers the question "which exploitable vulnerabilities exist in the application?".

## 1. When This Mode Activates

- **Only upon an explicit request** mentioning `ASVS`: "ASVS L2 audit", "ASVS L1, chapters V6–V8", "OWASP ASVS compliance check".
- Requests such as "OWASP", "OWASP Top 10", "check security", or "pentest" that do not mention `ASVS` **do not activate** ASVS mode — run Pentest mode (`SKILL.md`) right away instead.
- If the user asks to "verify compliance against a security standard" without naming the standard, ask whether they want Pentest mode or an OWASP ASVS compliance audit.

## 2. Selecting the Level

ASVS levels are cumulative: L2 includes all L1 requirements, and L3 includes all L1 and L2 requirements. The exact requirement count per level is reported by `scripts/asvs_requirements.py` for the loaded standard release (approximately: L1 — ~70, L2 — ~250, L3 — ~345). Documentation and architectural requirements appear across all three levels (including L1 and L2), with the highest proportion at L3.

If the target level is not specified in the request, **ask the user and wait for their reply**. Never pick a level on your own, even based on perceived data sensitivity. Prompt text:

> Specify the target OWASP ASVS level:
> - **L1** — baseline security: low-risk applications, an initial step toward compliance;
> - **L2** (recommended) — most applications handling personal or business-sensitive data;
> - **L3** — high-assurance critical systems: finance, healthcare, government, high-value data.
>
> Some requirements (documentation, external infrastructure, organizational controls) will require confirmation from the system owner if the evidence is not present in the repository. You can also scope the check to specific chapters, for example "L2, V6–V8".

## 3. Source of Requirements

Source priority:

1. **Latest stable release** from https://github.com/OWASP/ASVS/tags (resolved via the repository releases list). Only stable releases tagged `vX.Y.Z` / `vX.Y.Z_release` are selected (`draft`, `prerelease`, and the rolling `latest` tag are ignored). If the newest tag does not have an attached `*_en.csv` asset yet, the script automatically falls back to the previous stable release.
2. **Bundled CSV** `references/owasp-asvs.csv` (or a custom file via `--csv`) if downloading or parsing the network release fails (no internet access, GitHub API rate limit, or format change).

Both steps are handled by the cross-platform script `scripts/asvs_requirements.py` (runs on Linux, macOS, and Windows using only the Python 3.8+ standard library):

```bash
python scripts/asvs_requirements.py --level 2 --out ./asvs-checklist-L2.md
python scripts/asvs_requirements.py --level 2 --chapters V6-V8 --out ./asvs-checklist-L2.md
python scripts/asvs_requirements.py --level 2 --offline --out ./asvs-checklist-L2.md
python scripts/asvs_requirements.py --level 2 --csv /path/to/custom-asvs.csv --out ./asvs-checklist-L2.md

# Batch-update requirement statuses in the checklist without manually editing a large file:
python scripts/asvs_requirements.py --update ./asvs-checklist-L2.md \
    --set "V6.2.1|SAST + DAST|Pass|src/auth/dto.ts:18 — minLength(12)" \
    --set "V6.2.4|SAST|Fail|See card [MEDIUM] Missing breached password list check"
```

Script behavior notes:
- `--chapters` accepts a comma-separated list or chapter range (`V6,V7,V8`, `V6-V8`, `V6–V8`, `6-8`).
- If the `--out` file already exists, the script **refuses to overwrite** it without `--force` so existing audit progress is never lost accidentally.
- `--update <file>` with one or more `--set "REQ_ID|METHOD|STATUS|EVIDENCE"` arguments updates individual table rows in place without rewriting the entire file through model context.
- The script prints the active source (downloaded release version and URL, or local CSV with fallback reason) and the requirement breakdown by level — copy these details into section `0. Assessment Parameters` of the report. If you hit GitHub API rate limits, set the `GITHUB_TOKEN` environment variable.

If Python is unavailable in the environment, perform the equivalent steps manually: download the CSV of the latest stable release (`*_en.csv` excluding `legacy` filenames) or use `references/owasp-asvs.csv`, and filter rows where `L <= selected_level`. CSV columns: `chapter_id, chapter_name, section_id, section_name, req_id, req_description, L`.

**Never recite requirements from memory.** Requirement text and identifiers (`req_id`, e.g., `V6.2.1`) must come strictly from the CSV.

## 4. Workflow

1. **Scope.** Record the target level, chapters, environment (prod / stage / local), and available access: source code, environment configuration, logs, documentation, IdP settings. All rules in the "Boundaries and Rules" section of `SKILL.md` apply in full.
2. **Recon (Phases 0–1 from `SKILL.md`).** Identify the stack, build the route map, and catalog all conditional modules present in the project — this is essential for accurate applicability (`N/A`) decisions.
3. **Working checklist.** Generate the checklist via `scripts/asvs_requirements.py`. Save the file in a persistent session reports/artifacts directory (outside tracked application source files, or at a path specified by the user) so the link in the final report remains accessible.
4. **Applicability (`N/A`).** Immediately mark `N/A` for sections covering functionality objectively absent from the application (e.g., WebRTC, GraphQL, WebSocket, MFA, OAuth Authorization Server, unmanaged code), citing brief evidence of absence from Recon.
5. **Chapter-by-chapter verification (batched without cutting corners).** Verify chapters sequentially in descending risk order (for the standard ASVS chapter layout: V8 → V6 → V7 → V9 → V10 → V1 → V2 → V5 → V3 → V4 → V13 → V12 → V14 → V11 → V15 → V16 → V17; if chapter numbering differs in a newer release of the standard, follow chapter names). During full L2/L3 runs, proceed in batches of 3–4 chapters, checking **every sub-condition** inside the requirement text before marking `Pass`. Follow the verification methods mapped in Section 6.
6. **Recording progress.** Every item in a freshly generated checklist starts with status `—` (not yet verified). After completing each chapter (or batch of chapters), persist results via `python scripts/asvs_requirements.py --update <file> --set ...`, replacing `—` with `Pass` / `Fail` / `N/A` / `Not verified`. When resuming after a pause or context compaction, locate remaining `—` rows (`grep "| — |"`) and continue from the first unverified row.
7. **Report.** Compile the final report using the template in Section 7.

Any vulnerabilities discovered incidentally that fall outside the scoped ASVS requirements are reported in Section 5 as additional findings.

## 5. Statuses and Verification Methods

**Verification methods:**
- `SAST` — source code analysis;
- `DAST` — dynamic testing against the running application (request and response);
- `CFG` — environment, infrastructure, web server, build, and dependency configuration (SCA);
- `DOC` — project documentation or confirmation from the system owner.

Requirements calling for dynamic verification (`DAST`) are governed by Rule 6 in `SKILL.md`. Requirements inherently verified via `SAST`, `CFG`, or `DOC` do not require live HTTP requests (item (e) of Rule 6 in `SKILL.md`).

**Checklist statuses:**

| Status | When Used | Mandatory Evidence Column Content |
|---|---|---|
| `—` | Initial placeholder when generating the checklist (not yet verified) | By the end of the audit, zero rows in the selected scope may remain `—`. |
| `Pass` | Concrete evidence proves the requirement is satisfied | Exact `file:line`, HTTP request/response, configuration setting, or document reference. Writing "no issues found" without citing the inspected location is prohibited. |
| `Fail` | Concrete evidence proves the requirement is violated | Brief summary of the defect and a reference to the non-compliance card in Section 2 of the report. |
| `N/A` | Functionality governed by the requirement does not exist in the system | Evidence of absence (no corresponding dependencies, routes, schemas, or modules). |
| `Not verified` | Requirement applies, but cannot be verified with current access | Exact reason and what is needed to verify: access to prod config/logs/IdP, confirmation from the system owner, or DAST skipped under reasons (a/b/c) of Rule 6 in `SKILL.md`. |

**Documentation requirements** (sections with `Documentation` in `section_name` and requirements containing `documented` / `documentation` in `req_description`). Search the repository first (`docs/`, `README*`, ADRs, OpenAPI/Swagger specs, schema comments). If no documentation exists in the repository, mark `Not verified` and list a question for the system owner in Section 3 of the report. Mark `Fail` only if the owner confirms documentation does not exist, or if an existing document contradicts the requirement or actual implementation.

**Severity** for `Fail` cards reflects real-world exploitability and impact (using the scale in Phase 4 of `SKILL.md`), not the ASVS level number L1/L2/L3.

## 6. Verification Methods by Section

The table below maps ASVS sections to verification methods. If a downloaded release introduces new sections or renumbers existing ones, match them by `section_name` and `req_description`.

| Section | Method | Notes |
|---|---|---|
| V1.1 Encoding and Sanitization Architecture | SAST | Single decoding to canonical form prior to validation; output encoding performed as the final step |
| V1.2 Injection Prevention | SAST + DAST | SQL/NoSQL/OS/LDAP/XPath, contextual escaping for HTML/URL/CSS/HTTP headers (`payloads.md`) |
| V1.3 Sanitization | SAST + DAST | SSRF, SSTI, SVG, Markdown/CSS/XSL, ReDoS, SMTP/IMAP, JNDI, memcache — where functionality exists |
| V1.4 Memory, String, and Unmanaged Code | SAST | N/A for memory-safe managed languages without native bindings / `unsafe` / FFI (cite justification) |
| V1.5 Safe Deserialization | SAST + DAST | Restricting XML external entities (XXE), safe parsers, and strict type allowlists during deserialization |
| V2.1 Validation and Business Logic Documentation | DOC | Structural validation rules, cross-field rules, and business limits |
| V2.2 Input Validation | SAST + DAST | Positive allowlist validation enforced on a trusted server-side layer |
| V2.3 Business Logic Security | SAST + DAST | Step sequence enforcement, transactional integrity, race condition locks (TOCTOU, `advanced-vectors.md`) |
| V2.4 Anti-automation | DAST + CFG | Anti-automation controls and rate limits (without generating destructive DoS load) |
| V3.1 Web Frontend Security Documentation | DOC | Browser security feature requirements |
| V3.2 Unintended Content Interpretation | SAST + DAST | Safe text rendering, protection against DOM XSS and DOM clobbering |
| V3.3 Cookie Setup | SAST + DAST + CFG | `Secure`, `HttpOnly`, `SameSite` attributes, `__Host-`/`__Secure-` prefixes, cookie size |
| V3.4 Browser Security Mechanism Headers | DAST + CFG | `Strict-Transport-Security`, `Access-Control-Allow-Origin`, `Content-Security-Policy` (`frame-ancestors`), `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `Cross-Origin-Opener-Policy` |
| V3.5 Origin Separation | SAST + DAST | CSRF defenses, proper HTTP methods, `origin` verification in `postMessage`, avoiding JSONP, XSSI protection |
| V3.6 External Resource Integrity | SAST + DAST | Subresource Integrity (SRI) for external scripts and stylesheets |
| V3.7 Other Browser Security Considerations | SAST + DAST + CFG | Open Redirect protection, absence of deprecated client technologies, HSTS preload |
| V4.1 Generic Web Service Security | SAST + DAST + CFG | Accurate `Content-Type` and `charset`, HTTP→HTTPS redirects, validation of proxy headers (`X-Forwarded-*`), allowed HTTP methods |
| V4.2 HTTP Message Structure Validation | CFG + SAST | `Content-Length`/`Transfer-Encoding` consistency, protection against HTTP Request Smuggling and CRLF injection (active smuggling testing only with explicit permission) |
| V4.3 GraphQL | SAST + DAST | Only when GraphQL is present: query depth/cost limits, disabling introspection in prod |
| V4.4 WebSocket | SAST + DAST | Only when WebSocket is present: `wss://`, `Origin` check on handshake, session tokens |
| V5.1 File Handling Documentation | DOC | Permitted MIME types, extensions, and size limits (including extracted archives) |
| V5.2 File Upload and Content | SAST + DAST | Size limits, extension and magic-bytes checks, protection against zip bombs, symlinks, and pixel floods (no DoS in prod) |
| V5.3 File Storage | SAST + DAST + CFG | Preventing server-side execution of uploaded files, safe server-generated filenames, Path Traversal and Zip Slip defenses |
| V5.4 File Download | SAST + DAST + CFG | Ignoring/encoding user-supplied filenames in `Content-Disposition` (RFC 6266), antivirus scanning (CFG/DOC) |
| V6.1 Authentication Documentation | DOC | Brute-force protections, password blocklists, documentation of all authentication pathways |
| V6.2 Password Security | SAST + DAST | Length (8 to ≥64 characters), no forced periodic rotation or arbitrary composition rules, breached password checks, paste allowed |
| V6.3 General Authentication Security | SAST + DAST + CFG | Brute-force / credential-stuffing defenses, no default accounts, MFA for sensitive systems, anti-enumeration |
| V6.4 Factor Lifecycle and Recovery | SAST + DAST | No knowledge-based security questions, secure password recovery that never bypasses MFA, short-lived activation codes |
| V6.5 Multifactor Authentication (MFA) | SAST + DAST | Only when MFA is present: single-use codes, CSPRNG, entropy, lifetime, and hashed secrets |
| V6.6 Out-of-Band Authentication Mechanisms | SAST + DAST | Only when OOB (SMS/email/push) is present: binding codes to the initiating request, rate limiting; SMS/PSTN allowed at L2 only when stronger alternatives exist and risks are disclosed, prohibited at L3 |
| V6.7 Cryptographic Authentication | SAST + CFG | Only when FIDO/WebAuthn/certificates are present: key protection and unique challenge nonces |
| V6.8 Authentication with an External Identity Provider | SAST + DAST + CFG | Only when SSO/SAML/OIDC is present: anti-spoofing across multiple IdPs, signature verification, and SAML/JWT assertion replay protection |
| V7.1 Session Management Documentation | DOC | Idle and absolute session timeouts, concurrent session limits, federated sessions |
| V7.2 Fundamental Session Management Security | SAST + DAST | Backend session token verification, dynamic CSPRNG generation, token rotation upon authentication (Session Fixation defense) |
| V7.3 Session Timeout | SAST + DAST + CFG | Enforced termination upon both idle timeout and absolute session lifetime |
| V7.4 Session Termination | SAST + DAST | Full server-side invalidation on logout and user disablement/deletion, revoking other sessions upon credential/factor changes |
| V7.5 Defenses Against Session Abuse | SAST + DAST | Re-authentication before modifying sensitive account attributes, viewing and revoking active sessions |
| V7.6 Federated Re-authentication | SAST + DAST + CFG | Only when SSO is present: session lifetime synchronization between RP and IdP |
| V8.1 Authorization Documentation | DOC | Access control matrix across functions, records, fields, and contextual attributes |
| V8.2 General Authorization Design | SAST + DAST | Access control enforced at function level (BFLA), object level (BOLA/IDOR), and property/field level (BOPLA) |
| V8.3 Operation Level Authorization | SAST + DAST | Mandatory permission enforcement on a trusted server-side layer, immediate effect of permission revocation |
| V8.4 Other Authorization Considerations | SAST + DAST + CFG | Tenant isolation in multi-tenant systems (Cross-Tenant), defense-in-depth for administrative interfaces |
| V9.1 Token Source and Integrity | SAST + DAST | Only for self-contained tokens (JWT, etc.): signature/MAC verification, algorithm allowlist (forbidding `none`), trusted keys |
| V9.2 Token Content | SAST + DAST | Validation of `exp`/`nbf`, token type/purpose, and intended audience (`aud`) |
| V10 OAuth 2.0 and OIDC | SAST + DAST + CFG | Only when OAuth/OIDC is present. Section **V10.1** applies to all roles; **V10.2, V10.5** when the app acts as an OAuth/OIDC Client; **V10.3** when acting as a Resource Server (API); **V10.4, V10.6, V10.7** when implementing an Authorization Server / OpenID Provider itself (if the provider is external and out of scope, mark these sections `N/A` naming the provider) |
| V11.1 Cryptographic Inventory and Documentation | DOC | Key management policy, inventory of keys/algorithms/certificates, and cryptographic migration plan |
| V11.2–V11.6 Cryptography Implementation | SAST + CFG | Vetted libraries, minimum 128-bit security strength, AEAD (e.g., AES-GCM; no ECB or PKCS#1 v1.5), password hashing via Argon2/bcrypt/scrypt/PBKDF2, CSPRNG |
| V11.7 Cryptography for Data in Use | CFG + DOC | Memory encryption and minimizing plaintext exposure in memory (L3) |
| V12.1 General TLS Security Guidance | DAST + CFG | TLS 1.2 / 1.3 only, strong cipher suites, client mTLS certificate validation, OCSP Stapling |
| V12.2 HTTPS Communication with External Facing Services | DAST + CFG | Mandatory TLS for external traffic and publicly trusted certificates |
| V12.3 Service to Service Communication Security | SAST + CFG | Encryption and strict TLS certificate validation for internal and outbound service calls |
| V13.1 Configuration Documentation | DOC | Inventory of external connections, connection pools, resource limits, and secret rotation schedules |
| V13.2 Backend Communication Configuration | SAST + CFG | Authenticated service-to-service calls, no default credentials, outbound resource allowlists |
| V13.3 Secret Management | SAST + CFG | Dedicated secret store (Vault/KMS), zero secrets in code or build artifacts, least privilege |
| V13.4 Unintended Information Leakage | DAST + CFG | Blocking `.git`/`.svn` exposure, disabling debug modes, directory listing, and HTTP `TRACE`, restricting internal docs/monitoring endpoints, hiding version banners |
| V14.1 Data Protection Documentation | DOC | Sensitive data classification by protection tier and handling requirements |
| V14.2 General Data Protection | SAST + DAST + CFG | No secrets or PII in URLs/query strings, preventing server caching and leakage to third-party trackers, data minimization and file metadata stripping |
| V14.3 Client-side Data Protection | SAST + DAST | Clearing client storage on logout (`Clear-Site-Data`), `Cache-Control: no-store` on private responses, never storing sensitive data in `localStorage`/`sessionStorage`/`IndexedDB` |
| V15.1 Secure Coding and Architecture Documentation | DOC | Vulnerability remediation SLAs, software bill of materials (SBOM), inventory of resource-intensive and risky features |
| V15.2 Security Architecture and Dependencies | SAST + CFG | Ecosystem SCA dependency scanning, keeping components up to date, removing unused functionality in prod |
| V15.3 Defensive Coding | SAST + DAST | Returning only necessary fields, defenses against Mass Assignment, HTTP Parameter Pollution, Prototype Pollution (JS/TS), disabling automatic backend redirect following, accurate client IP resolution via trusted proxies |
| V15.4 Safe Concurrency | SAST + DAST | Thread-safe access to shared state, atomic check-and-act operations (TOCTOU defense) |
| V16.1 Security Logging Documentation | DOC | Log inventory across stack layers, log formats, and retention periods |
| V16.2–V16.4 Security Event Logging | SAST + CFG + DAST | Event metadata, UTC timestamps, preventing sensitive data in logs, logging authentication/authorization failures and validation rejections, Log Injection and tamper protection |
| V16.5 Error Handling | SAST + DAST | Generic client error messages without leaking internal structure or stack traces, fail-closed behavior on errors, global unhandled exception handler |
| V17 WebRTC | DAST + CFG | Only when TURN / media server / signaling is present: blocking internal IP ranges on TURN, DTLS/SRTP protection |

## 7. Report Template (ASVS Mode)

```markdown
### 0. Assessment Parameters
| Parameter | Value |
|---|---|
| Standard | OWASP ASVS (<version/source from script output>) |
| Level | L<N> |
| Chapters | all / list |
| Target & environment | {protocol}://{domain}:{port} (local / test / stage / prod) |
| SAST | done / skipped (reason) |
| DAST | done / skipped (reason) |
| Working checklist | <path to file> |

### 1. Compliance Summary
| Chapter | Requirements | Pass | Fail | N/A | Not verified |
|---|---|---|---|---|---|
| V1 ... | | | | | |
| Total | | | | | |

Verdict: <Compliant / Non-compliant / Compliance unconfirmed> at Level L<N>.

### 2. Non-Compliances (Fail)
#### [SEVERITY] Title (<req_id> / CWE-XXX)
- ASVS Requirement: <req_id> — brief summary
- Verification Method: DAST / SAST / CFG / DOC
- File & lines / configuration / document
- Non-compliance description
- Evidence (PoC request and response for DAST; exact code/config snippet for SAST/CFG)
- Remediation

### 3. Unverified Items and Questions for System Owner (Not verified)
| Requirement | Reason / What is needed to verify |
|---|---|

### 4. Not Applicable (N/A)
| Chapter / Section | Justification of absent functionality |
|---|---|

### 5. Additional Findings Outside ASVS
(formatted using the finding cards from SKILL.md)
```

Verdict rules for Section 1:
- "**Compliant** at Level L`<N>`" — only when there are zero `Fail` and zero `Not verified` items in the selected scope (every applicable requirement is `Pass`). If only a subset of chapters was assessed, state explicitly: "Compliant at Level L`<N>` within assessed chapters (`<list>`)".
- "**Non-compliant** at Level L`<N>`" — if at least one `Fail` exists.
- "**Compliance unconfirmed**" — if there are zero `Fail` items, but at least one `Not verified` item remains.

Do not paste the full working checklist into the report body; reference the path to the saved checklist file in Section 0 instead.

## 8. License and Attribution

OWASP ASVS © OWASP Foundation, licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The bundled file `references/owasp-asvs.csv` is distributed unmodified under this license. Official project page: https://owasp.org/www-project-application-security-verification-standard/.
