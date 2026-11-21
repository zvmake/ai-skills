# Security Review Checklist (SAST)

Static code inspection checklist. Walk through it as you review each module/file, then dynamically confirm candidate findings (see `owasp-top10.md`). Clearly distinguish between a "confirmed vulnerability" and a "theoretical risk" — for the latter, explicitly document the context and preconditions required for exploitation.

## A. Authentication and Access Control (AuthN / AuthZ / IDOR / Multi-Tenancy)

- Authorization enforced on every route and handler (presence of a Guard / Middleware / Filter / Policy).
- BOLA/IDOR vulnerabilities: verifying the current subject's permissions over the requested resource `id` (deriving the user identity from a trusted server-side session/token rather than path, query, or body parameters).
- Multi-tenant isolation (for B2B/SaaS applications): database queries, search, exports, and background jobs strictly filter by `tenantId` / `organizationId` bound to the user's server-side session rather than an unverified client header or parameter.
- JWT and session hygiene: allowlisted signing algorithm, expiration (`exp`), `iss`/`aud` validation, session ID regeneration upon login, and server-side revocation of active sessions and refresh tokens upon logout and password change.
- Account recovery: cryptographically strong, short-lived, single-use reset tokens, zero token leakage via `Referer`, and never building password reset URLs from unvalidated `Host`/`X-Forwarded-Host` headers.

## B. Input Validation and Injections (Input Validation & Injections)

- SQL / NoSQL / ORM Operator / Command Injection: strictly parameterized queries / ORM / Query Builder usage. No string concatenation or interpolation in database queries or OS shell calls, and never passing unvalidated JSON objects/dictionaries directly into ORM filter clauses (`{"$ne": null}`, `{"not": null}`, `**request.data`).
- Schema validation and HPP / CSV Injection defenses: incoming DTOs/models validated against strict schemas (e.g., `zod`/`class-validator`/`joi`, `Pydantic`, `jakarta.validation`, `FluentValidation`, `FormRequest`, `serde(deny_unknown_fields)`) stripping undeclared fields (Mass Assignment) and enforcing scalar vs. array types (preventing HTTP Parameter Pollution — passing an array instead of a string); when exporting CSV/XLSX spreadsheets, user values starting with `=`, `+`, `-`, `@` are escaped (preventing CSV/Formula Injection).
- Path Traversal and Zip Slip: path canonicalization and base-directory containment checks when reading/writing files and extracting archives (`zip`, `tar`, `gz`); generating safe server-side filenames rather than trusting user-supplied names, plus allowlist validation of extensions and file content signatures (magic bytes).
- SSRF: validating outbound URLs against scheme (`http`/`https`) and host allowlists; blocking IPv4 (`0.0.0.0/8`, `127.0.0.0/8`, `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `169.254.0.0/16` including `169.254.169.254`, `100.64.0.0/10`) and IPv6 (`::1`, `fc00::/7`, `fe80::/10`, IPv4-mapped `::ffff:0:0/96`) internal ranges; defending against DNS rebinding (resolving DNS once and connecting directly to the validated IP) and disabling automatic HTTP redirect following without re-validation.

## C. Client-Side Security (XSS, CSRF, Cookies, Headers, Cache)

- No unsafe HTML rendering without contextual escaping or tag-allowlist sanitization (e.g., `DOMPurify` in JS/TS, `nh3`/`bleach` in Python, `OWASP Java HTML Sanitizer`/`Jsoup` in Java, `HtmlSanitizer` in .NET, `HTMLPurifier` in PHP, `Loofah` in Ruby).
- CSRF protection on state-changing cookie-authenticated requests (`SameSite=Strict/Lax`, anti-CSRF tokens, `Origin` verification, and strict `Content-Type: application/json` enforcement rejecting `text/plain` form submissions).
- Session cookie attributes: mandatory `HttpOnly`, `Secure`, `SameSite`, and `__Host-`/`__Secure-` prefixes.
- Security headers and CORS: `Content-Security-Policy` (including `frame-ancestors`, which supersedes legacy `X-Frame-Options` in modern standards and ASVS), `Strict-Transport-Security` (HSTS), `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `Cache-Control: no-store` on sensitive responses; exact-match allowlist validation for CORS `Origin` without flawed `startsWith`/`endsWith`, unescaped regex dots, or `Origin: null`.

## D. Cryptography, Data Leakage, Logging, and Dependencies (Crypto, Secrets, Logging & SCA)

- Password storage and cryptography: hashing passwords exclusively with strong adaptive KDFs (`Argon2id`, `bcrypt`, `scrypt`, `PBKDF2`), generating tokens/codes via CSPRNG, using authenticated encryption (e.g., `AES-GCM`), and avoiding `ECB` mode or `MD5`/`SHA-1` for passwords.
- Zero API keys, passwords, or private certificates committed to the repository, git history, Docker images (`.dockerignore` excluding `.env`/`.git`), or client bundles; properly configured `.gitignore` and `.env.example`.
- API responses never serialize sensitive database model fields (password hashes, MFA secrets, tokens, internal notes).
- Logging and error handling: recording key security events (logins, authorization failures, privilege changes) without logging passwords, tokens, payment card numbers, or PII; returning generic error messages to clients without exposing stack traces or internal file paths.
- Dependencies (SCA): up-to-date lockfile present and zero known vulnerabilities reported by the ecosystem's native dependency auditor.

## E. Resilience and DoS (Rate Limiting & Resource Exhaustion)

- Rate limiting enforced on public and resource-intensive endpoints (login, registration, password reset, OTP dispatch, exports, heavy search).
- Size limits enforced on file uploads, extracted archives, and HTTP request bodies.
- Protection against ReDoS (catastrophic backtracking in regular expressions).

## F. Business Logic and Race Conditions (TOCTOU)

- Single-use resource replay: promo codes/coupons, invitations, password reset links, payment idempotency — verify whether database-level locking (transactions, unique constraints, `SELECT ... FOR UPDATE`) prevents "check-then-act" race conditions.
- Balance, limit, and quota deductions/credits — verify that balance checks and updates are not executed as separate non-atomic operations.
- Multi-step workflows (checkout, KYC, email/phone verification) — verify whether calling the final-step endpoint directly can bypass intermediate steps.
- Automated bulk actions by bots where "one user — one action" is expected (voting, likes, referral bonuses).

## G. OAuth / OIDC / SSO

- `redirect_uri`/`callbackURL` validated strictly against an exact-match allowlist rather than prefix/substring/regex matching.
- Presence and validation of `state` (CSRF protection in the OAuth flow) and `PKCE` (`code_verifier`/`code_challenge`) for public clients.
- Signature and `nonce` verification on `id_token` (OIDC), never decoding without cryptographic verification.
- Linking an external account to a local account by email without verifying provider email ownership (`email_verified`) — account takeover risk.
- Storage and transport of `access_token`/`refresh_token`/`code` — ensuring none leak into URLs, `Referer` headers, or logs.

## H. Advanced Injections and Deserialization (Check When Applicable Functionality Exists)

- **XXE** — when parsing XML/SOAP/SVG/DOCX: verify that `DTD` and external entities are explicitly disabled in the XML parser.
- **SSTI** — when server-side templating is used (Jinja2, Twig, Thymeleaf, FreeMarker, EJS, Handlebars, Nunjucks, Pug, ERB, etc.): user input must be passed strictly as data context, never concatenated into template strings prior to compilation.
- **Insecure deserialization** — never deserializing untrusted input with unsafe formats (`pickle`, `yaml.load` without `SafeLoader`, `ObjectInputStream`, `BinaryFormatter`, `unserialize`, `Marshal.load`).
- **Prototype Pollution (JavaScript/TypeScript only)** — deep recursive object merging (`lodash.merge`, `_.defaultsDeep`, custom recursive merge) with user-supplied JSON without filtering `__proto__`/`constructor`/`prototype`.

## I. Open Redirect / Clickjacking / Cache Poisoning

- Redirect parameters (`redirect`, `next`, `returnUrl`, `redirect_uri`) validated against an allowlist of domains/paths rather than `startsWith('/')` (bypassed via `//evil.example`) or substring domain checks.
- CSP `frame-ancestors` directive (plus `X-Frame-Options` for legacy compatibility) present on pages with sensitive actions (verified with an active `<iframe>` PoC rather than header inspection alone; ASVS L2 specifically requires `frame-ancestors`).
- Handling of `X-Forwarded-Host`/`X-Forwarded-Proto`/`Host` headers — ensuring they are never used unvalidated when constructing absolute URLs (preventing web cache poisoning and password reset poisoning).

## J. Conditional Modules (Check Only If Present in the Stack)

- **GraphQL**: `introspection`/`playground` disabled in production; authorization enforced on every resolver and field resolver rather than only on the root route; query depth and complexity limits enforced (preventing alias/batching DoS).
- **WebSocket / Real-time gateways**: authorization enforced during the handshake **and** inside every message handler; permission checks before subscribing to a room/channel; per-client message rate limits.
- **Incoming Webhooks and payment callbacks**: mandatory constant-time cryptographic signature verification (HMAC/provider scheme), `timestamp`/unique `event_id` validation against replay attacks, and inability to spoof order/payment status callbacks without a valid signature.
- **File storage (S3-compatible)**: presigned URL TTL and scope restrictions, no public ACLs on private buckets, and forced `Content-Disposition: attachment` plus `X-Content-Type-Options: nosniff` when serving user-uploaded files (preventing XSS via `.html`/`.svg`).
- **LLM / AI integrations**: separation of system instructions and user input (Prompt Injection), zero secrets in system prompts, server-side RAG context isolation scoped to the current user/tenant, escaping and sanitizing model output prior to browser rendering, server-side authorization checks on tool calling, and `max_tokens`/input length quotas (preventing Unbounded Consumption / Denial of Wallet).
- **SSR / Server Actions / BaaS (Next.js, Nuxt, Remix, SvelteKit, Supabase)**: server-side authorization and schema validation inside every `'use server'` Action and API Route Handler (not solely in `layout`/middleware), no full ORM model leakage exposing private fields in `__NEXT_DATA__`/RSC payloads, Row Level Security (RLS) enabled on Supabase/PostgREST tables, and zero `SERVICE_ROLE_KEY` exposure on the client.

## Rules for Working with This Checklist

- Do not refactor code style or optimize performance unless it directly impacts security. Do not alter working business logic unnecessarily.
- Never propose fixes that weaken security controls: wildcard CORS (`origin: '*'`), disabling TLS certificate verification (`rejectUnauthorized: false`, `verify=False`, `InsecureSkipVerify: true`), disabling CSP, or hardcoding tokens/passwords.
- Treat every input parameter, uploaded file, HTTP header, and external API response as untrusted by default (zero trust).
- When a risk is theoretical (an edge case), state the exact context and exploitation preconditions explicitly to avoid false positives.
