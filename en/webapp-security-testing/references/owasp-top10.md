# OWASP Top 10 — Detailed Test Cases (Dynamic + Static)

For each category: what to look for in source code (SAST) and how to confirm it against a running application (DAST). Take ready-to-use payloads from `payloads.md`.

## A01: Broken Access Control (IDOR / BOLA / BFLA / Cross-Tenant / Privilege Escalation)

**What to look for in code**
- Endpoints missing permission middleware/guards; `id`/`userId`/`tenantId` read from path parameters, query strings, headers, or request bodies without verifying ownership and organization membership against the server-side session/token.
- Roles and permissions checked solely on the client (SPA router, hidden UI controls), while the server executes requests without enforcing its own check.

**How to confirm**
1. Create two users (A and B, and for B2B/SaaS also two separate organizations/tenants). As user B, create a test resource (`{B_id}`). Log in as user A.
2. Request B's resource using A's token: `GET /api/items/{B_id}`.
3. If the response returns B's data, IDOR is confirmed.
4. Repeat for state-changing methods (`PATCH/PUT/DELETE /api/items/{B_id}` — test deletion strictly against the dedicated test object `{B_id}` so existing environment data is never harmed) and for list/search/export endpoints by swapping `tenantId` / `organizationId`.
5. For roles: have a regular `user` invoke an administrative route or action — `/api/admin/users`.
6. Call private endpoints with no token at all and with an invalid/expired token.

## A02: Cryptographic Failures

- JWTs without expiration or algorithm enforcement, weak `secret`, transmitting passwords/tokens without TLS.
- Confirm: Base64-decode the JWT and inspect `alg` and `exp`; if `alg=none` is accepted, forge an unsigned token (strictly against your authorized target).

### JWT — Deep-Dive Attacks (Always Check If JWT Is Used)

- **`alg=none`**: change the header to `{"alg":"none","typ":"JWT"}` and strip the signature (leave the third segment empty or omit it) — check whether the server accepts the token. Payload and step-by-step guide are in `payloads.md`.
- **RS256 → HS256 key confusion**: if the server supports both algorithms, sign the token using `HS256` with the server's public RSA key (typically exposed at `/.well-known/jwks.json` or in its certificate) as the HMAC secret. If the server verifies tokens without strictly pinning `alg`, the forged token will pass.
- **`kid` injection**: if the header contains `kid` (key ID) and the server resolves keys dynamically from it (e.g., reading a file or URL), test path traversal (`kid: "../../../../dev/null"`, signing with an empty key) or SQL injection if `kid` is passed into a database query.
- **Weak/guessable secret**: when `alg=HS256`, run an offline dictionary check against the signature (`hashcat -m 16500` offline, generating zero server load) — common hits include `secret`, `changeme`, and the project name.
- **Missing `aud`/`iss` validation**: a token issued for a different client/service is accepted by the current API. Verify whether the server checks `audience`/`issuer` rather than signature and `exp` alone.
- **Far-future or missing `exp`**: decode the payload and inspect token lifetime; overly long-lived access tokens amplify impact if leaked.

### OAuth2 / OIDC / SSO (Always Check If External Auth Is Present — Google/GitHub/Enterprise IdP)

**What to look for in code**
- `redirect_uri`/`callback URL` validation: exact allowlist matching versus `startsWith`/substring/regex checks — the latter can almost always be bypassed.
- Presence and verification of `state` (CSRF protection in the OAuth flow) and `PKCE` (`code_verifier`/`code_challenge`) for public clients.
- Signature and `nonce` verification on `id_token` (OIDC) — rather than decoding without cryptographic verification.
- Where tokens are stored after exchange (`access_token`, `refresh_token`) — `localStorage` versus `HttpOnly` cookies; whether tokens appear in URLs (query strings) and consequently leak into server logs, `Referer` headers, and browser history.

**How to confirm**
1. Replace `redirect_uri` with a domain resembling the legitimate one under your control (`{protocol}://{domain}.evil.example`, `{protocol}://{domain}@evil.example`, appending `/../evil`) — check whether the authorization server accepts it.
2. Omit or tamper with the `state` parameter in the authorization request — verify whether the callback endpoint rejects mismatches.
3. If the authorization `code` flow is used without PKCE on a public client (SPA/mobile app), test intercepting or replaying an `authorization code` (code reuse) across sessions.
4. Check whether `access_token`/`code` leaks via the `Referer` header when navigating from the callback page or loading third-party assets (external images/scripts).
5. For `id_token`: modify the payload without recomputing the signature — it must be rejected; also test `alg=none` on `id_token` just like a standard JWT.

## A03: Injection (SQL / NoSQL / Command)

**SQL**
- In code, look for raw SQL queries and string concatenation/interpolation in database calls (see the construct matrix in `attack-surface.md`).
- Dynamically: supply `' OR '1'='1` and comment variants (`--`) in parameters; compare responses (altered result sets / HTTP 500 errors / schema disclosure). Injection is indicated when application behavior shifts specifically in response to syntax-breaking payloads rather than ordinary input variations.

**NoSQL and ORM Operator Injection**
- If a Mongo-style store or an ORM accepting nested filter objects (Prisma, Sequelize, Django ORM) is used: send an operator object such as `{"$ne": null}` / `{"not": null}` / `{"startsWith": ""}` in the JSON body instead of an expected string (for instance, in `password` or `resetToken`) and check whether the query condition is bypassed.

**Command**
- For parameters reaching OS shell execution calls (see the construct matrix in `attack-surface.md`), test injection via `;`, `&&`, `$(...)`, and backticks (see `payloads.md`).

## A04: Insecure Design

- Password reset flows lacking secondary verification, unlimited attempts, account existence disclosure (user enumeration).
- Confirm: compare responses for existing versus non-existent emails across login, registration, and password recovery (status code, response text, or response timing).

## A05: Security Misconfiguration

- Allowing arbitrary `Origin` values in CORS (including `*`, `Origin: null`, and prefix/suffix/unescaped-dot regex flaws) alongside `Access-Control-Allow-Credentials: true`, missing `HttpOnly`/`Secure`/`SameSite` flags on session cookies, missing `Content-Security-Policy` (`frame-ancestors`), `Strict-Transport-Security` (HSTS), `X-Content-Type-Options: nosniff`, `Referrer-Policy`, missing `Cache-Control: no-store` on responses containing private data, stack traces and internal structure exposed in 500 responses, debug mode left enabled in production.
- Confirm: run `curl -I` against the API to inspect headers and `Set-Cookie`; test responses with `Origin: https://evil.example`, `Origin: https://{domain}.evil.example`, and `Origin: null`; send malformed JSON and check whether stack traces or internal file paths leak.

## A06: Vulnerable and Outdated Components (Supply Chain)

- Audit dependencies with the stack's native SCA tool (`npm audit` / `pnpm audit`, `pip-audit` / `safety`, `govulncheck`, `mvn dependency-check:check`, `dotnet list package --vulnerable`, `composer audit`, `bundle audit`), check for outdated package versions, and verify lockfile presence.

## A07: Identification and Authentication Failures

- Brute-forcing login/OTP without rate limiting, weak password policy, JWTs missing `exp`, storing refresh tokens in `localStorage`, failing to invalidate existing sessions/tokens upon logout or password change, reusable or long-lived password reset tokens, reset token leakage via `Referer`.
- Confirm: submit multiple failed logins in a row to see whether throttling/lockout triggers; verify whether an old token/session still works after logout or password change; test whether a password reset link can be used more than once.

## A08: Software and Data Integrity Failures

- Insecure deserialization of untrusted data, missing cryptographic signature verification on incoming webhooks, missing dependency and asset integrity checks (lockfiles, SRI on external scripts).

## A09: Security Logging and Monitoring Failures

- Logging passwords, tokens, keys, or PII to stdout or log files; failing to record critical security events (logins, authorization failures, privilege changes).

## A10: Server-Side Request Forgery (SSRF)

- User-supplied URLs/addresses passed into a server-side HTTP client (see `attack-surface.md`).
- Confirm: supply `http://127.0.0.1:{port}`, `http://169.254.169.254/latest/meta-data/`, `http://[::1]`, and `http://localhost`, checking whether internal resources are fetched (via response body or timing), as well as bypasses via HTTP redirects. Use your own callback endpoint or local listener to observe outbound connections.

## Mapping to OWASP API Security Top 10

When the application exposes an HTTP/REST/GraphQL API, cross-check against the [OWASP API Security Top 10](https://owasp.org/API-Security/) alongside the standard OWASP Top 10, as several API-specific risk categories provide sharper focus:

| API Top 10 | Mapping / Clarification | Additional Checks |
|---|---|---|
| API1: Broken Object Level Authorization | = IDOR/BOLA (A01) | See Section A01 above |
| API2: Broken Authentication | = A07 | See Section A07 and the JWT/OAuth deep-dive above |
| API3: Broken Object Property Level Authorization | Excessive Data Exposure + Mass Assignment | Verify that the API does not return fields unneeded by the client (`password`, `internalNotes`, unrelated relations) — filtering must happen server-side (explicit field selection / output DTO), never "the frontend just hides it". Test Mass Assignment: send extra fields (`role: "admin"`, `isVerified: true`, `balance: 999999`, `tenantId: "..."`) during registration or profile update and check whether they persist without field allowlisting. |
| API4: Unrestricted Resource Consumption | = Rate limiting/DoS, broader scope | Enforce limits not only on auth endpoints, but also on expensive operations (exports, search, report generation, large file uploads) and array/page sizes (`?limit=999999` pagination abuse). |
| API5: Broken Function Level Authorization | = BFLA, part of A01 | Test access to admin operations by changing HTTP methods or API versions, not solely via explicit `/admin` paths. |
| API6: Unrestricted Access to Sensitive Business Flows | Business logic abuse | Check whether sensitive business flows (checkout, transfers, sign-ups) can be automated at scale by bots without friction, CAPTCHA, or step-up confirmation. |
| API7: Server Side Request Forgery | = A10 | See Section A10 above |
| API8: Security Misconfiguration | = A05 | See Section A05 above |
| API9: Improper Inventory Management | Deprecated/undocumented API versions | Probe for older API versions (`/api/v1/` alongside `/api/v2/`), forgotten debug/internal endpoints, and externally reachable staging environments. |
| API10: Unsafe Consumption of APIs | Blind trust in third-party APIs | If the app fetches data from external APIs and trusts their responses without validation (injection via upstream payloads), treat it as a distinct attack vector — especially on webhook receivers. |

## Cross-Cutting Web Vulnerabilities (XSS, CSRF, File Upload, Rate Limiting)

These vulnerability classes map into OWASP Top 10 categories (`XSS → A03 Injection`, `CSRF & Path Traversal → A01 Broken Access Control`, `File Upload & Rate Limiting → A04 Insecure Design / API4`) and must be checked on every web application:

### XSS (Reflected / Stored / DOM)
- **Code**: disabling template/framework auto-escaping (`dangerouslySetInnerHTML`, `bypassSecurityTrustHtml`, `v-html`, `|safe`, `th:utext`, `@Html.Raw`, `{!! !!}`), writing directly to `innerHTML`/`document.write` without sanitization (`DOMPurify`), or reflecting raw input in responses without encoding.
- **Reflected**: pass `<script>alert(document.domain)</script>` (or `<img src=x onerror=...>`) in a parameter and inspect whether it lands unencoded in the HTML response.
- **Stored**: save a payload through a form/profile field and open the page where it renders to see whether it executes.
- **DOM**: check whether payloads from `location.hash`, `location.search`, or `postMessage` reach DOM sinks unsanitized.
- Use payloads from `payloads.md` and record whether input is HTML-encoded (`&lt;script&gt;`).

### CSRF
- State-changing requests authenticated via cookies lacking `SameSite` and lacking a CSRF token, or JSON endpoints accepting `Content-Type: text/plain` / `application/x-www-form-urlencoded` (bypassing CORS preflight).
- Confirm: inspect `Set-Cookie` for `SameSite`, `HttpOnly`, and `Secure`; if session state relies on cookies without an anti-CSRF token or strict `Origin`/`Content-Type: application/json` enforcement, provide an HTML PoC form as evidence.

### File Upload / Path Traversal / Zip Slip
- Uploading files without validating both file extension and actual content signature (magic bytes), server-side or browser-side execution of uploaded files (`.html`/`.svg` served without `Content-Disposition: attachment` and `X-Content-Type-Options: nosniff`), reading/writing files via user-supplied paths, or extracting archives without validating member paths (`../` or `..\` inside zip/tar — Zip Slip).
- Confirm: upload a benign test `.html`/`.svg`; supply `../../etc/passwd` (Linux/macOS), `..\..\Windows\win.ini` (Windows), or `..%2f..%2f` in file parameters.

### Rate Limiting / DoS
- Missing rate limits on authentication endpoints or unrestricted request payload sizes.
- Confirm: send N consecutive requests and observe whether throttling or lockout engages.

## Reporting Findings
Document every confirmed vulnerability using the report template (see `SKILL.md`, Phase 4), including the PoC request, expected versus actual response, and exact source location (for gray-box assessments).
